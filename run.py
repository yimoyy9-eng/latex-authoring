"""Run on an inspected, isolated project copy with no stale build products."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def build(main, engine, backend):
    """Use only with a dedicated, trusted source folder. Keep build evidence beside it."""
    if engine not in ('pdflatex','xelatex','lualatex') or backend not in ('auto','none','bibtex','biber'):
        raise ValueError('unsupported engine/backend')
    if main.suffix!='.tex' or main.name.startswith('-') or not main.is_file():
        raise ValueError('expected an existing .tex entry point')
    report = dict(main=main.name,engine=engine,steps=[],status='partial')
    src = main.parent
    if src == src.parent or any(p.is_symlink() for p in src.rglob('*')):
        raise ValueError('use a dedicated project without symlinks')
    build_dir = Path(tempfile.mkdtemp(prefix='tex-pass-',dir=src.parent))
    report['directory'] = str(build_dir)
    skip=shutil.ignore_patterns('.git','__pycache__','*.aux','*.log','*.fls','*.toc',
        '*.bcf','*.blg','*.out','*.run.xml','*.fdb_latexmk','pass-*.txt',main.stem+'.pdf')
    shutil.copytree(src,build_dir,ignore=skip,dirs_exist_ok=True)
    main = build_dir/main.name
    if not shutil.which(engine):
        return dict(report,reason='missing engine: '+engine)
    report['version']=subprocess.run([engine,'--version'],timeout=10,stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,text=True,errors='replace').stdout.splitlines()[:2]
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
        pdf = main.with_suffix('.pdf')
        if pdf.exists():
            pdf.rename(main.parent/f'pass-{n}-{main.name}.pdf')
        ok = call(tex)
        log = main.with_suffix('.log')
        text = log.read_text(encoding='utf-8',errors='replace') if log.exists() else ''
        issues = [s for s in text.splitlines() if re.search(
            r'^!|^.+\.(?:tex|sty|cls|bbl):\d+: |undefined (?:references|citations|control sequence)|'
            r'(?:Citation|Reference) .+ undefined|(?:please |^|: )(?:re-?run|run Biber)\b(?! checks)|'
            r'Label\(s\) may have changed|multiply defined|Missing character:|Fatal error|'
            r'Warning: .*?(?:rerun |has changed|not found|substitut)',s,re.I)]
        layout = [s for s in text.splitlines() if 'Overfull ' in s or 'Float too large' in s]
        report['layout']=layout[:50]
        report['steps'][-1]['diagnostics'] = issues[:60]
        if not ok or not text:
            return dict(report,reason='inspect first error in last pass',first_error=next(iter(issues),None))
        if not pdf.is_file() or 'No pages of output' in text:
            return dict(report,reason='current pass produced no PDF')
        if n==0:
            if backend=='auto':
                backend = 'biber' if main.with_suffix('.bcf').exists() else (
                    'bibtex' if any(r'\bibdata' in f.read_text(errors='replace')
                                    for f in build_dir.rglob('*.aux')) else 'none')
            report['backend'] = backend
            if backend!='none' and not call([backend,main.stem]):
                return dict(report,reason='bibliography failed')
        elif n >= (1 if backend=='none' else 2) and not issues:
            pdf = main.with_suffix('.pdf')
            if pdf.exists() and pdf.read_bytes().startswith(b'%PDF'):
                labels='\n'.join(f.read_text(errors='replace') for f in sorted(build_dir.rglob('*.aux')))
                report['labels']=re.findall(r'\\newlabel\{([^}]+)',labels)
                report['bibitems']=re.findall(r'\\bibcite\{([^}]+)',labels)
                return dict(report,status='compiled',pdf=pdf.name,
                            review='layout warnings' if layout else 'inspect content and layout')
    return dict(report,reason='review final diagnostics and PDF')

if __name__=='__main__':
    print(json.dumps(build(Path(sys.argv[1]).resolve(), *sys.argv[2:]),ensure_ascii=False,indent=2))
