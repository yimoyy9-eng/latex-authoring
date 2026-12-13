"""Run on an inspected, isolated project copy with no stale build products."""
import json, re, shutil, subprocess, sys
from pathlib import Path

def build(main, engine, backend):
    if engine not in ('pdflatex','xelatex','lualatex') or backend not in ('auto','none','bibtex','biber'):
        raise ValueError('unsupported engine/backend')
    if main.suffix!='.tex' or main.name.startswith('-') or not main.is_file():
        raise ValueError('expected an existing .tex entry point')
    report = dict(main=main.name,engine=engine,steps=[],status='partial')
    if any(main.with_suffix(x).exists() for x in ('.pdf','.aux','.bcf','.bbl','.log')):
        return dict(report,reason='use a fresh source directory')
    def call(cmd):
        n = len(report['steps'])+1
        name = f'pass-{n}.txt'
        step = dict(command=cmd,log=name)
        report['steps'].append(step)
        with (main.parent/name).open('xb') as f:
            try:
                p = subprocess.run(cmd,cwd=main.parent,stdout=f,stderr=subprocess.STDOUT,
                                   stdin=subprocess.DEVNULL,timeout=95)
                step['code'] = p.returncode
            except (OSError,subprocess.TimeoutExpired) as err:
                step['error'] = str(err)
                return False
        return p.returncode==0
    tex = [engine,'-no-shell-escape','-interaction=nonstopmode','-halt-on-error',
           '-file-line-error','-recorder',main.name]
    for n in range(4):
        ok = call(tex)
        log = main.with_suffix('.log')
        text = log.read_text(encoding='utf-8',errors='replace') if log.exists() else ''
        issues = [s for s in text.splitlines() if re.search(
            r'^!|:\d+: |undefined|Rerun|run Biber|multiply defined|Overfull|Missing character|Fatal error',s,re.I)]
        report['steps'][-1]['diagnostics'] = issues[:60]
        if not ok or not text:
            return dict(report,reason='inspect first error in last pass')
        if n==0:
            if backend=='auto':
                aux = main.with_suffix('.aux')
                backend = 'biber' if main.with_suffix('.bcf').exists() else (
                    'bibtex' if aux.exists() and r'\bibdata' in aux.read_text(errors='replace') else 'none')
            if backend!='none' and not call([backend,main.stem]):
                return dict(report,reason='bibliography failed')
        elif n >= (1 if backend=='none' else 2) and not issues:
            pdf = main.with_suffix('.pdf')
            if pdf.exists() and pdf.read_bytes().startswith(b'%PDF'):
                return dict(report,status='compiled',pdf=pdf.name)
    return dict(report,reason='review final diagnostics and PDF')

if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1]).resolve(), *sys.argv[2:]),ensure_ascii=False,indent=2))
