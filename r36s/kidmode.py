# Kid mode for the R36S (ArkOS). Usage: kidmode.py install|restore
import os,sys,re,shutil,subprocess,time,glob,traceback
ROOT=os.environ.get('KIDMODE_ROOT','')
P=ROOT+'/roms/_kidmode'; H=ROOT+'/home/ark'
ES=H+'/.emulationstation/es_settings.cfg'
RA=[H+'/.config/retroarch/retroarch.cfg',H+'/.config/retroarch32/retroarch.cfg']
ORIG=P+'/original'; DIA=P+'/diagnostics'; LOG=P+'/log.txt'
def log(*a):
    s=time.strftime('%H:%M:%S ')+' '.join(str(x) for x in a)
    with open(LOG,'a') as h: h.write(s+'\n')
def run(*c):
    if ROOT: log('(dry run)',*c); return ''
    try:
        r=subprocess.run(list(c),stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=90); o=r.stdout.decode('utf8','replace').strip()
        log(' '.join(c),'->',r.returncode,o[:300]); return o
    except Exception as e: log(' '.join(c),'ERROR',e); return ''
def read(p): return open(p,encoding='utf8',errors='surrogateescape').read()
def write(p,s):
    st=os.stat(p) if os.path.exists(p) else os.stat(os.path.dirname(p)); t=p+'.new'
    with open(t,'w',encoding='utf8',errors='surrogateescape') as h: h.write(s); h.flush(); os.fsync(h.fileno())
    try: os.chown(t,st.st_uid,st.st_gid); os.chmod(t,st.st_mode&0o777 if os.path.exists(p) else 0o644)
    except OSError as e: log('permissions',p,e)
    os.replace(t,p)
def save(p):
    d=ORIG+p[len(ROOT):]
    if os.path.exists(p) and not os.path.exists(d): os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copyfile(p,d)
def diag():
    os.makedirs(DIA,exist_ok=True)
    for p in [ES,H+'/.emulationstation/es_input.cfg',ROOT+'/etc/emulationstation/es_systems.cfg',ROOT+'/usr/bin/emulationstation/emulationstation.sh']+RA:
        if os.path.exists(p):
            s=read(p); s='\n'.join(l for l in s.split('\n') if not re.search(r'pass|token|username|wifi|psk|cheevos_|stream_key',l,re.I))
            open(DIA+'/'+p[len(ROOT):].strip('/').replace('/','_'),'w',encoding='utf8',errors='replace').write(s)
    if not ROOT:
        run('systemctl','cat','emulationstation'); run('amixer'); run('ls','-la',H+'/.emulationstation',H+'/.emulationstation/themes','/etc/emulationstation/themes')
ES_VALUES=[('string','UIMode','Kid'),('string','ThemeSet','kidmode'),('string','GamelistViewStyle','grid'),('string','DefaultGridSize',''),
('string','CollectionSystemsAuto','favorites'),('string','CollectionSystemsCustom',''),('string','StartupSystem','favorites'),
('bool','StartupOnGameList','true'),('bool','HideSystemView','true'),('bool','QuickSystemSelect','false'),('bool','CollectionShowSystemInfo','false'),
('bool','ShowHelpPrompts','false'),('bool','ScreenSaverControls','false'),('bool','ForceKiosk','false'),('bool','ForceDisableFilters','false'),
('string','favorites.defaultView',''),('string','favorites.gridSize','')]
def es_settings(s):
    for t,n,v in ES_VALUES: s=re.sub(r'[ \t]*<(?:bool|string|int|float) name="%s" value="[^"]*"\s*/>[ \t]*\r?\n?'%re.escape(n),'',s)
    new=''.join('<%s name="%s" value="%s" />\n'%a for a in ES_VALUES if a[2]!='')
    if '</config>' in s: return s.replace('</config>',new+'</config>')
    return s.rstrip('\n')+'\n'+new
KEYS='menu_toggle close_content reset toggle_fast_forward hold_fast_forward toggle_slowmotion hold_slowmotion rewind pause_toggle frame_advance load_state save_state state_slot_increase state_slot_decrease play_replay record_replay disk_eject_toggle disk_next disk_prev shader_toggle shader_next shader_prev cheat_toggle cheat_index_plus cheat_index_minus screenshot recording_toggle streaming_toggle turbo_fire_toggle game_focus_toggle toggle_fullscreen desktop_menu_toggle runahead_toggle preempt_toggle fps_toggle toggle_statistics ai_service netplay_ping_toggle netplay_host_toggle netplay_game_watch netplay_player_chat overlay_next osk_toggle audio_mute'.split()
RA_VALUES={'input_quit_gamepad_combo':'7','input_menu_toggle_gamepad_combo':'0','quit_press_twice':'false','confirm_quit':'false','kiosk_mode_enable':'true',
'config_save_on_exit':'false','savestate_auto_save':'false','savestate_auto_load':'false','network_cmd_enable':'false','audio_volume':'-8.000000'}
def ra_settings(s):
    d=dict(RA_VALUES)
    for k in KEYS: d['input_%s_btn'%k]='nul'; d['input_%s_axis'%k]='nul'
    out=[l for l in s.split('\n') if l.split('=')[0].strip() not in d]
    return '\n'.join(out).rstrip('\n')+'\n'+''.join('%s = "%s"\n'%x for x in sorted(d.items()))
def controllers():
    r=set()
    try:
        for l in read(ROOT+'/proc/bus/input/devices').split('\n'):
            if l.startswith('N: Name='): r.add(l[8:].strip().strip('"'))
    except Exception as e: log('controllers',e)
    log('devices',sorted(r)); out=[]
    for b in ('retroarch','retroarch32'):
        for p in glob.glob(H+'/.config/'+b+'/autoconfig/**/*.cfg',recursive=True):
            m=re.search(r'input_device\s*=\s*"([^"]*)"',read(p))
            if m and m.group(1) in r: out.append(p)
    return out
def clean_autoconfig(s):
    bad={'input_%s_%s'%(k,x) for k in KEYS for x in ('btn','axis')}
    return '\n'.join(l for l in s.split('\n') if l.split('=')[0].strip() not in bad)
def stop_es():
    run('systemctl','stop','emulationstation')
    for i in range(20):
        if ROOT or subprocess.call(['pgrep','-x','emulationstatio'],stdout=subprocess.DEVNULL)!=0: break
        time.sleep(1)
def put_back():
    for b,_,fs in os.walk(ORIG):
        for f in fs:
            s=os.path.join(b,f); d=ROOT+s[len(ORIG):]
            if os.path.isdir(os.path.dirname(d)): write(d,read(s)); log('restored',d)
def install():
    for p in [ES]+RA[:1]:
        if not os.path.exists(p): raise RuntimeError('missing '+p)
    stop_es(); autos=controllers()
    for p in [ES]+RA+autos: save(p)
    td=H+'/.emulationstation/themes'; os.makedirs(td,exist_ok=True)
    if os.path.isdir(td+'/kidmode'): shutil.rmtree(td+'/kidmode')
    shutil.copytree(P+'/theme/kidmode',td+'/kidmode')
    if not ROOT: run('chown','-R','--reference='+H+'/.emulationstation',td+'/kidmode'); run('chmod','-R','a+rX',td+'/kidmode')
    write(ES,es_settings(read(ES)))
    for p in RA:
        if os.path.exists(p): write(p,ra_settings(read(p))); log('updated',p)
    for p in autos: write(p,clean_autoconfig(read(p))); log('updated',p)
    run('amixer','-q','sset','Playback','60%'); run('alsactl','store')
    a=ROOT+'/roms/ports/SetupConsole.sh'
    g=ROOT+'/roms/ports/gamelist.xml'; s=read(g)
    write(g,re.sub(r'\s*<game>(?:(?!</game>).)*SetupConsole\.sh.*?</game>','',s,flags=re.S))
    if os.path.exists(a): os.replace(a,P+'/SetupConsole.sh')
    open(P+'/INSTALLED','w').write('ok\n'); log('INSTALLED OK')
def main():
    log('=====',sys.argv[1:],sys.version.split()[0])
    try: diag()
    except Exception: log(traceback.format_exc())
    try:
        if sys.argv[1]=='install': install()
        else:
            stop_es(); put_back()
            if os.path.exists(P+'/INSTALLED'): os.remove(P+'/INSTALLED')
        ok=True
    except Exception:
        log(traceback.format_exc()); ok=False
        if sys.argv[1]=='install':
            try: put_back()
            except Exception: log(traceback.format_exc())
    run('sync')
    if ok: run('systemctl','reboot')
    else: run('systemctl','start','emulationstation')
if __name__=='__main__': main()
