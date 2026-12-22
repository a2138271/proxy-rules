"""Build Shadowrocket from the same provider order used by OpenClash."""
from pathlib import Path
import argparse
from ipaddress import ip_network
import yaml

ROOT = Path(__file__).resolve().parent
URL = 'https://raw.githubusercontent.com/a2138271/proxy-rules/main/'
# Node names are resolved on the device. No server credentials belong here.
CHOICES = r'(?i)^(other|Bandwagon|reality-proxy|homess|日本 · reality-proxy|美国 · homess)$'
MEDIA = r'(?i)(新加坡|新加玻|Singapore|🇸🇬|香港|Hong[ ._-]*Kong|🇭🇰|(?:^|[^a-z])(?:HK|SG)(?:[^a-z]|$)|^(?:other|Bandwagon|reality-proxy|homess|日本 · reality-proxy|美国 · homess)$)'
GROUPS = {
    'Claude 专用组': f'select,PROXY,policy-regex-filter={CHOICES},policy-select-name=homess',
    '其他 AI 专用组': f'select,PROXY,policy-regex-filter={CHOICES},policy-select-name=other',
    '通用代理': 'select,PROXY,DIRECT,policy-regex-filter=(?i)^(other|Bandwagon|reality-proxy|homess|日本 · reality-proxy|美国 · homess)$,policy-select-name=other',
    '广告拦截': 'select,REJECT,DIRECT,policy-select-name=REJECT',
}

def read_yaml(path):
    return yaml.safe_load((ROOT / path).read_text(encoding='utf-8'))

def generate(config):
    providers = config['rule-providers']
    common = {'ai', 'claude', 'proxy', 'direct', 'reject'}
    if set(providers) == common | {'streaming'}:
        netflix = hbo = '影视专用组'
    elif set(providers) == common | {'netflix', 'hbo'}:
        netflix, hbo = 'Netflix 专用组', 'HBO 专用组'
    else:
        raise ValueError('Expected streaming or both netflix and hbo')
    groups = dict(GROUPS)
    for name in (netflix, hbo):
        groups[name] = f'select,policy-regex-filter={MEDIA}'
    used, seen = set(), {}
    lines = ['# Generated locally. Update the provider YAML files and rebuild.',
             '[Proxy Group]', *[f'{name} = {options}' for name, options in groups.items()],
             '', '[Rule]']

    def add(rule, policy):
        if policy not in groups and policy != 'DIRECT':
            raise ValueError(f'Unknown policy {policy}')
        kind, value, *options = rule.split(',')
        if not value or options not in ([], ['no-resolve']):
            raise ValueError(f'Invalid rule {rule}')
        if kind in ('IP-CIDR', 'IP-CIDR6', 'SRC-IP-CIDR'):
            ip_network(value, strict=False)
        elif kind not in ('DOMAIN','DOMAIN-SUFFIX','DOMAIN-KEYWORD','PROCESS-NAME','GEOIP'):
            raise ValueError(f'Unknown rule type {kind}')
        key = kind, value.lower()
        if key in seen:
            if seen[key] != policy:
                raise ValueError(f'Conflicting policies for {rule}')
            return
        seen[key] = policy
        lines.append(','.join([kind, value, policy, *options]))

    for entry in config['rules']:
        kind, value, *tail = entry.split(',')
        if kind == 'RULE-SET':
            provider = providers[value]
            filename = provider['url'].split('/')[-1]
            if provider['url'] != URL + filename or not filename.startswith('clash-'):
                raise ValueError(f'Non-local provider {value}')
            rules = read_yaml(filename)['payload']
            if not rules or value in used:
                raise ValueError(f'Empty or repeated provider {value}')
            used.add(value)
            for rule in rules:
                # Earlier dedicated rules take priority over legacy shared lists.
                kind, domain, *_ = rule.split(',')
                if value in ('direct','proxy') and (kind, domain.lower()) in seen:
                    continue
                add(rule, tail[0])
        elif kind == 'MATCH':
            lines.append(f'FINAL,{value}')
        else:
            add(','.join([kind,value,*tail[1:]]), tail[0])
    if used != set(providers) or lines[-1] != 'FINAL,通用代理':
        raise ValueError('Missing provider or final policy')
    # These examples also catch a broad keyword listed before a dedicated group.
    tests = {'claude.ai':'Claude 专用组','api.anthropic.com':'Claude 专用组',
             'chatgpt.com':'其他 AI 专用组','gemini.google.com':'其他 AI 专用组',
             'copilot.microsoft.com':'其他 AI 专用组','cdn.oaistatic.com':'其他 AI 专用组',
             'persistent.oaistatic.com':'DIRECT','www.netflix.com':netflix,
             'a.nflxvideo.net':netflix,'play.max.com':hbo,
             'www.hbomax.com':hbo,'default.beam-apac.prd.api.discomax.com':hbo,
             'fast.com':netflix,'www.youtube.com':'通用代理',
             'store.playstation.com':'DIRECT','ad.doubleclick.net':'广告拦截'}
    for host, expected in tests.items():
        for (kind, value), policy in seen.items():
            if ((kind == 'DOMAIN' and host == value)
                or (kind == 'DOMAIN-SUFFIX' and (host == value or host.endswith('.'+value)))
                or (kind == 'DOMAIN-KEYWORD' and value in host)):
                if policy != expected:
                    raise ValueError(f'{host} matched {policy}, expected {expected}')
                break
        else:
            raise ValueError(f'No explicit policy for {host}')
    return '\n'.join(lines) + '\n'

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('config', type=Path, help='Private OpenClash YAML or the public mapping example')
    parser.add_argument('output', type=Path, help='New local .conf file outside the repository')
    args = parser.parse_args()
    if ROOT in args.output.resolve().parents or args.output.suffix != '.conf':
        parser.error('Choose a local .conf path outside the repository')
    result = generate(read_yaml(args.config.resolve()))
    with args.output.open('x', encoding='utf-8') as output:
        output.write(result)
