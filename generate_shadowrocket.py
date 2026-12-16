from pathlib import Path
import yaml

root = Path(__file__).resolve().parent
groups = [('openai', '🤖 OpenAI'), ('proxy', 'PROXY'), ('direct', 'DIRECT')]
lines = ['# Generated from clash-*.yaml', '[Proxy Group]',
         '🤖 OpenAI = select, policy-regex-filter=^other$', '', '[Rule]']
# Match the desktop update host before the broader oaistatic.com rule.
update_host = 'DOMAIN,persistent.oaistatic.com'
static_suffix = 'DOMAIN-SUFFIX,oaistatic.com'
static_exception = f'AND,(({static_suffix}),(NOT,(({update_host}))))'
lines.append(f'{update_host},DIRECT')
seen = {update_host: 'DIRECT'}
for name, policy in groups:
    rules = yaml.safe_load((root / f'clash-{name}.yaml').read_text())['payload']
    for rule in rules:
        # Shadowrocket already handles this exception at the top of [Rule].
        if name == 'openai' and rule == static_exception:
            rule = static_suffix
        kind, value, *options = rule.split(',')
        if options not in ([], ['no-resolve']):
            raise ValueError(f'Unexpected rule options: {rule}')
        if rule in seen:
            if seen[rule] != policy:
                raise ValueError(f'Conflicting policies for {rule}')
            continue
        seen[rule] = policy
        lines.append(','.join([kind, value, policy, *options]))
lines.extend(['GEOIP,CN,DIRECT', 'FINAL,PROXY'])
(root / 'shadowrocket.conf').write_text('\n'.join(lines) + '\n')
