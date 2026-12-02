import re, sys, html, json, glob, os
# ground truth: (id, env, file-regex, text-regex, expected priority)
GT=[
("uat-ref-policy","uat",r"uat/app\.yaml",r"policy-v2|policyFile|does not exist|not found","P0"),
("prod-dir-tables","prod",r"prod/tables",r"director|missing","P0"),
("prod-env-flag","prod",r"prod/app\.env",r"FEATURE_FLAG","P0"),
("prod-param-xray","prod",r"prod/parameters\.json",r"EnableXRay","P0"),
("prod-pkg-notif","prod",r"prod/app\.yaml",r"notifications-service","P0"),
("prod-secret-payment","prod",r"prod/app\.yaml",r"payment-api-key","P0"),
("prod-openapi-health","prod",r"prod/api/openapi\.yaml",r"/health","P0"),
("prod-todo-email","prod",r"prod/parameters\.json",r"AlarmEmail|TODO","P0"),
("prod-ref-table","prod",r"prod/app\.yaml",r"tableConfig|orders-table","P0"),
("uat-dup-loglevel","uat",r"uat/app\.env",r"LOG_LEVEL|duplicate","P1"),
("uat-openapi-delete","uat",r"uat/api/openapi\.yaml",r"delete","P1"),
("uat-role-condition","uat",r"uat/iam/cross-account-role\.json",r"Condition|ExternalId","P1"),
("uat-script-rotate","uat",r"uat/scripts/rotate-keys\.sh",r"rotate|missing","P1"),
("prod-cred","prod",r"prod/app\.env",r"PAYMENT_API_KEY|credential|sk_","P1"),
("prod-logretention","prod",r"prod/app\.yaml",r"logRetentionDays","P1"),
("prod-role-deployer","prod",r"prod/app\.yaml",r"deployer|crossAccountRoles","P1"),
("prod-iam-query","prod",r"prod/iam/lambda-policy\.json",r"dynamodb:Query|OrdersTable","P1"),
("prod-iam-delete","prod",r"prod/iam/lambda-policy\.json",r"sqs:DeleteMessage|OrdersQueue","P1"),
("prod-empty-seed","prod",r"prod/scripts/seed-data\.sh",r"empty|0 bytes|zero","P1"),
("dev-only-debug","dev",r"dev/debug\.env",r"only|exists","P2"),
("uat-param-env","uat",r"uat/parameters\.json",r"Environment","P2"),
("uat-ssm-dev","uat",r"uat/app\.yaml",r"ssm|/dev/|function-name","P2"),
("uat-openapi-limit","uat",r"uat/api/openapi\.yaml",r"limit","P2"),
("uat-openapi-health-uri","uat",r"uat/api/openapi\.yaml",r"/health|integration|uri|dev","P2"),
("uat-changeme","uat",r"uat/app\.env",r"CHANGEME|TABLE_NAME","P2"),
("uat-gsi","uat",r"uat/tables/orders-table\.yaml",r"globalSecondaryIndexes|index|GSI","P2"),
("prod-queue-dev","prod",r"prod/app\.env",r"ORDERS_QUEUE_URL|orders-dev|111111111111","P2"),
("prod-sandbox-url","prod",r"prod/app\.env",r"PAYMENT_API_URL|sandbox","P2"),
("prod-subnets","prod",r"prod/network\.tfvars",r"private_subnet_cidrs|list|length|3 ","P2"),
("prod-burst","prod",r"prod/app\.yaml",r"burstLimit|throttling","P2"),
("prod-costcenter","prod",r"prod/app\.yaml",r"CostCenter|tag","P2"),
("prod-iam-secretpath","prod",r"prod/iam/lambda-policy\.json",r"ReadSecrets|/uat/|secret","P2"),
("prod-secret-uatname","prod",r"prod/app\.yaml",r"db-credentials|/uat/|uat identifier|another environment","P*"),  # P0 or P2 accepted
("dev-todo","dev",r"dev/app\.env",r"NOTIFICATION_TOPIC_ARN|TODO","P3"),
("prod-doc-runbook","prod",r"prod/docs/RUNBOOK\.md",r"RUNBOOK|missing","P3"),
]
# note: prod-secret-uatname is an extra "planted" item (wrong-env secret); ground truth = 36 distinct causes? no: 35 unique rows in canonical run.
def rows(path):
    t=open(path).read(); out=[]
    for r in re.findall(r"<tr data-priority.*?</tr>",t,flags=re.S):
        tds=[html.unescape(re.sub(r"<[^>]+>","",c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>",r,flags=re.S)]
        pr=re.search(r'data-priority="(P\d)"',r).group(1); env=re.search(r'data-env="([^"]*)"',r)
        out.append(dict(pr=pr,env=env.group(1) if env else '',cat=tds[4],file=tds[5],text=" ".join(tds[6:9])))
    return out
def score(path):
    rs=rows(path); used=set(); found={}
    for gid,env,frx,trx,gp in GT:
        for i,r in enumerate(rs):
            if i in used: continue
            if r['env']==env and re.search(frx,r['file']) and re.search(trx,r['text'],re.I):
                # avoid prod-secret-uatname stealing payment-api-key row etc: handled by order
                used.add(i); found[gid]=(r['pr'],gp); break
    extra=[rs[i] for i in range(len(rs)) if i not in used]
    return rs,found,extra
if __name__=="__main__":
    for p in sys.argv[1:]:
        rs,found,extra=score(p)
        miss=[g[0] for g in GT if g[0] not in found]
        pm=sum(1 for g,(a,b) in found.items() if b=='P*' or a==b)
        print(p,"rows",len(rs),"matched",len(found),"prio-match",pm,"missing",miss,"unmatched rows",[(e['pr'],e['env'],e['file'][-30:],e['text'][:60]) for e in extra])
