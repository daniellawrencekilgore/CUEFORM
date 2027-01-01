"""Stand-in CLI programs for offline macOS CI. Never use a real provider account."""
import base64
import json
import sys
from pathlib import Path

program = dict(kind='mixed', variables=[], rationale='Two test tones',
               layers=[['Low', 'gauss(f,110,110)'], ['High', '0.01+clip((f-200)/200)']])
args = sys.argv[1:]
if Path(sys.argv[0]).name == 'claude':
    if args == ['auth', 'status']:
        print(json.dumps(dict(loggedIn=True, authMethod='claude.ai')))
    else:
        assert args[0] == '-p' and args[args.index('--model')+1] == 'claude-opus-5-6'
        assert args[args.index('--effort')+1] == 'medium'
        prompt = sys.stdin.read()
        assert 'Signal: ' in prompt and 'no raw audio' in prompt and 'base64,' not in prompt
        print(json.dumps(dict(modelUsage={'claude-opus-5-6': {}}, result=json.dumps(program))))
elif args == ['login','status']:
    print('Logged in using ChatGPT')
else:
    assert 'app-server' in args
    model = 'gpt-6.3-astra'
    def emit(**kw):
        print(json.dumps(kw), flush=True)
    for line in sys.stdin:
        msg = json.loads(line)
        method = msg['method']
        if method == 'initialized':
            continue
        data = msg['params']
        if method == 'initialize':
            result = {}
        elif method == 'model/list':
            result = dict(data=[dict(model=model, inputModalities=['audio'],
                                     supportedReasoningEfforts=[dict(reasoningEffort='medium')])])
        elif method == 'thread/start':
            assert data['model'] == model and data['ephemeral']
            result = dict(model=model, isolatedDynamicTools=True, thread=dict(id='testing'))
        elif method == 'turn/start':
            assert data['model'] == model and data['effort'] == 'medium'
            prompt, audio = data['input']
            assert 'Signal: ' in prompt['text'] and audio['type']=='audio'
            wave = base64.b64decode(audio['url'].split(',',1)[1], validate=True)
            assert wave[:4] == b'RIFF' and wave[8:12] == b'WAVE' and len(wave) > 120000
            result = dict(turn=dict(id='test-attachment'))
        else:
            raise AssertionError(method)
        emit(id=msg['id'], result=result)
        if method == 'turn/start':
            ids = dict(threadId='testing', turnId='test-attachment')
            program['heard'] = 'Synthetic test response'
            for item in [dict(type='userMessage',content=[dict(type='audio')]),
                         dict(type='agentMessage',text=json.dumps(program))]:
                emit(method='item/completed', params=dict(**ids,item=item))
            emit(method='turn/completed', params=dict(**ids,turn=dict(id=ids['turnId'],status='completed')))
