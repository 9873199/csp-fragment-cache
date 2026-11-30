import sys
from django.conf import settings
settings.configure(SECRET_KEY='public-offline-test',DEBUG=False,INSTALLED_APPS=['csp'],TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','APP_DIRS':True}])
import django
django.setup()
from csp.constants import NONCE,SELF,HEADER
from csp.middleware import CSPMiddleware
from django.test import RequestFactory,override_settings
from django.template import Template,Context
from django.http import HttpResponse
rf=RequestFactory();mw=CSPMiddleware(lambda r:HttpResponse())
with override_settings(CONTENT_SECURITY_POLICY={'DIRECTIVES':{'script-src':[SELF,NONCE]}}):
    template=Template('{% load csp %}{% script %}console.log(1){% endscript %}')
    r1=rf.get('/');mw.process_request(r1);body1=template.render(Context({'request':r1}));n1=str(r1.csp_nonce);resp1=mw.process_response(r1,HttpResponse(body1))
    r2=rf.get('/');mw.process_request(r2)
    body2=template.render(Context({'request':r2})) if sys.argv[1]=='fresh' else body1
    n2=str(r2.csp_nonce);resp2=mw.process_response(r2,HttpResponse(body2))
    matched=n2 in body2 and n2 in resp2[HEADER]
    print('Two requests have distinct nonces: '+str(n1!=n2))
    print('First body matches its response header: '+str(n1 in body1 and n1 in resp1[HEADER]))
    print('Second body matches its response header: '+str(matched))
    print('Full HTML and nonce values are intentionally not printed')
    print(('Fresh rendering: ' if sys.argv[1]=='fresh' else 'Cached fragment requirement: ')+('PASS' if matched else 'FAIL'))
    sys.exit(not matched)
