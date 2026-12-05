#!/usr/bin/env python3
"""Static checks, optional Terraform validation, and read-only AWS verification."""
import argparse
import ipaddress
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TF = ROOT / 'infra/terraform'

def run(*args, cwd=ROOT):
    return subprocess.run(args, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE).stdout

def require(condition, message):
    if not condition:
        raise RuntimeError(message)
    print('PASS ' + message)

def static():
    module = json.loads((TF/'modules/network/main.tf.json').read_text())
    resources = module['resource']
    for name in ('dev', 'stage', 'prod'):
        root = json.loads((TF/f'environments/{name}/network.tf.json').read_text())
        vpc = ipaddress.ip_network(root['module']['network']['cidr'])
        require(vpc.prefixlen == 16, name + ' /16 address allocation')
        require(root['provider']['aws']['allowed_account_ids'] == ['${var.expected_account_id}'], name + ' account guard')
    require(all(not x['map_public_ip_on_launch'] for x in resources['aws_subnet'].values()), 'no automatic public IPs')
    require(resources['aws_default_security_group']['restricted']['ingress'] == [] and resources['aws_default_security_group']['restricted']['egress'] == [], 'default SG closed')
    require(resources['aws_s3_bucket_public_access_block']['evidence']['block_public_policy'], 'evidence public policy blocked')
    require(resources['aws_kms_key']['data']['enable_key_rotation'], 'KMS rotation enabled')
    require(resources['aws_flow_log']['main']['traffic_type'] == 'ALL', 'flow logs configured')
    require('aws_secretsmanager_secret_version' not in resources, 'no secret value managed by Terraform')
    for env in ('dev','stage','prod'):
        require('use_lockfile = true' in (TF/f'environments/{env}/backend.hcl.example').read_text(), env + ' state locking')

def full():
    run('terraform','fmt','-check','-recursive',str(TF))
    for root in [TF/'bootstrap'] + [TF/f'environments/{e}' for e in ('dev','stage','prod')]:
        run('terraform','init','-backend=false','-input=false',cwd=root)
        run('terraform','validate',cwd=root)
        print('PASS Terraform validation: '+root.name)

def live(region, account):
    root = TF/'environments/dev'
    out = {k:v['value'] for k,v in json.loads(run('terraform','output','-json',cwd=root)).items()}
    def aws(*args):
        return json.loads(run('aws','--region',region,'--output','json',*args))
    require(aws('sts','get-caller-identity')['Account'] == account, 'expected AWS account')
    vpc=out['vpc_id']
    subs=aws('ec2','describe-subnets','--subnet-ids',*out['private_subnet_ids'])['Subnets']
    require(len(subs)==3 and len({s['AvailabilityZone'] for s in subs})==3 and all(s['VpcId']==vpc and not s['MapPublicIpOnLaunch'] for s in subs),'private subnets across three AZs')
    tables=aws('ec2','describe-route-tables','--filters',f'Name=vpc-id,Values={vpc}')['RouteTables']
    for s in subs:
        rt=[t for t in tables if any(a.get('SubnetId')==s['SubnetId'] for a in t['Associations'])]
        require(len(rt)==1 and any(r.get('DestinationCidrBlock')=='0.0.0.0/0' and r.get('NatGatewayId') in out['nat_gateway_ids'] and r.get('State')=='active' for r in rt[0]['Routes']) and not any(r.get('GatewayId','').startswith('igw-') for r in rt[0]['Routes']), 'private NAT routing '+s['SubnetId'])
    sg=aws('ec2','describe-security-groups','--group-ids',out['workload_security_group_id'])['SecurityGroups'][0]
    require(not sg['IpPermissions'] and len(sg['IpPermissionsEgress'])==1 and sg['IpPermissionsEgress'][0].get('FromPort')==443 and sg['IpPermissionsEgress'][0].get('ToPort')==443 and sg['IpPermissionsEgress'][0].get('IpProtocol')=='tcp','workload SG HTTPS-only egress / no ingress')
    b=out['evidence_bucket']
    require(all(aws('s3api','get-public-access-block','--bucket',b)['PublicAccessBlockConfiguration'].values()),'evidence public access blocked')
    require(aws('s3api','get-bucket-versioning','--bucket',b)['Status']=='Enabled','evidence versioning')
    enc=aws('s3api','get-bucket-encryption','--bucket',b)['ServerSideEncryptionConfiguration']['Rules'][0]['ApplyServerSideEncryptionByDefault']
    require(enc['SSEAlgorithm']=='aws:kms' and enc['KMSMasterKeyID']==out['kms_key_arn'],'evidence KMS encryption')
    require(aws('kms','get-key-rotation-status','--key-id',out['kms_key_arn'])['KeyRotationEnabled'],'KMS rotation')
    require(aws('secretsmanager','describe-secret','--secret-id',out['secret_arn'])['KmsKeyId']==out['kms_key_arn'],'secret encryption metadata')
    f=aws('ec2','describe-flow-logs','--flow-log-ids',out['flow_log_id'])['FlowLogs'][0]
    require(f['FlowLogStatus']=='ACTIVE' and f['TrafficType']=='ALL' and f.get('DeliverLogsStatus')=='SUCCESS','flow log delivery')
    e=aws('ec2','describe-vpc-endpoints','--vpc-endpoint-ids',out['s3_endpoint_id'])['VpcEndpoints'][0]
    require(e['State']=='available' and e['VpcId']==vpc,'S3 endpoint available')
    print('PASS selected live controls; IAM review and account isolation remain manual')

def main():
    ap=argparse.ArgumentParser()
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument('--full',action='store_true')
    mode.add_argument('--live',action='store_true')
    ap.add_argument('--region',default='us-east-1')
    ap.add_argument('--account')
    a=ap.parse_args()
    try:
        static()
        if a.full: full()
        elif a.live:
            if not a.account: ap.error('--live requires --account')
            live(a.region,a.account)
        else: print('SKIP Terraform and AWS checks (use --full or --live)')
        return 0
    except (RuntimeError, subprocess.CalledProcessError, OSError, KeyError, IndexError, ValueError) as exc:
        print('FAIL:',exc,file=sys.stderr)
        return 1

if __name__=='__main__': sys.exit(main())
