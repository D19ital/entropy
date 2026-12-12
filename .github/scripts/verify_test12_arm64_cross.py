"""Static/package checks for a pinned ARM64 cross-build; never execute the app."""
from pathlib import Path, PurePosixPath
import hashlib,json,os,platform,plistlib,shutil,stat,struct,subprocess,sys,tempfile,zipfile
EXPECTED='0573e98fb44590a2527934a1ba73c70dae5c883b'
sha=lambda data:hashlib.sha256(data).hexdigest()
def output(*args,cwd=None):return subprocess.check_output(args,cwd=cwd,text=True,stderr=subprocess.STDOUT).strip()
def macho_sections(raw):
 assert len(raw)>=32
 magic,cpu,sub,filetype,count,size,flags,reserved=struct.unpack_from('<8I',raw)
 assert magic==0xfeedfacf and cpu==0x100000c and filetype in [2,6,8], 'not thin ARM64 Mach-O'
 assert 32+size<=len(raw);pos=32;sections={}
 for _ in range(count):
  cmd,length=struct.unpack_from('<II',raw,pos);assert length>=8 and pos+length<=32+size
  if cmd==0x19:
   assert length>=72;seg=raw[pos+8:pos+24].rstrip(b'\0').decode();nsects=struct.unpack_from('<I',raw,pos+64)[0];assert 72+nsects*80<=length
   for j in range(nsects):
    p=pos+72+j*80;sect=raw[p:p+16].rstrip(b'\0').decode();n=struct.unpack_from('<Q',raw,p+40)[0];offset=struct.unpack_from('<I',raw,p+48)[0];kind=struct.unpack_from('<I',raw,p+64)[0]&255
    if kind in [1,12,18] or not n:continue
    assert offset+n<=len(raw);key=seg+','+sect;assert key not in sections;sections[key]={'size':n,'sha256':sha(raw[offset:offset+n])}
  pos+=length
 assert pos==32+size and '__TEXT,__text' in sections
 return sections

def main():
 source=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();assert not out.exists();assert platform.system()=='Darwin' and platform.machine()=='x86_64'
 assert output('git','rev-parse','HEAD',cwd=source)==EXPECTED
 tree=output('git','rev-parse','HEAD^{tree}',cwd=source);assert tree=='a8504ca7f7538e5a1a463dc380d9866692e49a31'
 assert not output('git','status','--porcelain','--untracked-files=no',cwd=source)
 compiler=source/'target/aarch64-apple-darwin/release/entropy';app=source/'dist/macos/Entropy.app';binary=app/'Contents/MacOS/entropy'
 compiled=compiler.read_bytes();bundled=binary.read_bytes();sections=macho_sections(compiled);assert macho_sections(bundled)==sections,'signed package changed compiled section bytes'
 assert output('lipo','-archs',str(binary))=='arm64';assert stat.S_IMODE(binary.stat().st_mode)==0o755
 output('plutil','-lint',str(app/'Contents/Info.plist'));info=plistlib.loads((app/'Contents/Info.plist').read_bytes());assert info['CFBundleIdentifier']=='com.ergohaven.entropy' and info['CFBundleExecutable']=='entropy' and info['LSMinimumSystemVersion']=='11.0'
 output('codesign','--verify','--deep','--strict',str(app));signature=output('codesign','-d','--verbose=4',str(app));assert 'Signature=adhoc' in signature
 native=[]
 for p in app.rglob('*'):
  if not p.is_file():continue
  with p.open('rb') as f:magic=f.read(4)
  if magic!=b'\xcf\xfa\xed\xfe':
   assert magic not in [b'\xfe\xed\xfa\xcf',b'\xca\xfe\xba\xbe',b'\xbe\xba\xfe\xca',b'\xce\xfa\xed\xfe'],('unexpected embedded native format',str(p))
   continue
  assert output('lipo','-archs',str(p))=='arm64';macho_sections(p.read_bytes())
  links=output('otool','-L',str(p));dependencies=[line.strip().split(' (compatibility version',1)[0] for line in links.splitlines()[1:] if line.strip()]
  assert all(dep.startswith(('/System/Library/','/usr/lib/')) for dep in dependencies),('non-system dependency',dependencies)
  loads=output('otool','-l',str(p));assert 'LC_RPATH' not in loads, 'unexpected unresolved rpath'
  native.append({'path':str(p.relative_to(app)),'sha256':sha(p.read_bytes()),'architecture':'arm64','dependencies':dependencies})
 assert native and any(p['path']=='Contents/MacOS/entropy' for p in native)
 archives=list((source/'dist/macos').glob('*-macos-arm64.app.zip'));assert len(archives)==1;archive=archives[0]
 with zipfile.ZipFile(archive) as z:
  assert z.testzip() is None;names=z.namelist();assert len(names)==len(set(names))
  for name in names:
   q=PurePosixPath(name);assert not q.is_absolute() and '..' not in q.parts and q.parts[0] in ['Entropy.app','__MACOSX']
   if name.startswith('Entropy.app/') and not name.endswith('/'):
    local=source/'dist/macos'/name;assert local.is_file() and z.read(name)==local.read_bytes()
  zipbinary=z.getinfo('Entropy.app/Contents/MacOS/entropy');assert ((zipbinary.external_attr>>16)&0o111)==0o111 and z.read(zipbinary)==bundled
  with tempfile.TemporaryDirectory(prefix='entropy-cross-readback-',dir=os.environ['RUNNER_TEMP']) as temp:
   z.extractall(temp);restored=Path(temp)/'Entropy.app';(restored/'Contents/MacOS/entropy').chmod(0o755);output('codesign','--verify','--deep','--strict',str(restored))
 report={'status':'PASS_ARM64_CROSS_BUILD_PACKAGE_VERIFIED','source_sha':EXPECTED,'source_tree':tree,'diagnostic_sha':os.environ['GITHUB_SHA'],'run_id':os.environ['GITHUB_RUN_ID'],'run_attempt':os.environ['GITHUB_RUN_ATTEMPT'],'runner_os':platform.system(),'runner_arch':platform.machine(),'target':'aarch64-apple-darwin','compiler_sha256':sha(compiled),'packaged_executable_sha256':sha(bundled),'compiler_and_packaged_executable_byte_equal':compiled==bundled,'all_compiled_nonzerofill_section_hashes_equal_after_signing':True,'compiled_sections':sections,'embedded_native_files':native,'bundle_identifier':info['CFBundleIdentifier'],'version':info['CFBundleShortVersionString'],'minimum_os':info['LSMinimumSystemVersion'],'signature':'ad-hoc; codesign deep/strict verified before and after ZIP extraction','signature_details':signature,'archive_name':archive.name,'archive_sha256':sha(archive.read_bytes()),'archive_size':archive.stat().st_size,'zip_members':names,'CRC_all_members_and_executable_permissions_verified':True,'native_Apple_Silicon_execution':False,'Gatekeeper_or_notarization_acceptance':False,'feature_source_or_workflow_modified':False,'original_native_CI_check_still_cancelled':True}
 out.mkdir();shutil.copy2(archive,out/archive.name);(out/'verification.json').write_text(json.dumps(report,indent=2));(out/'SHA256SUMS').write_text(''.join(f'{sha(p.read_bytes())}  {p.name}\n' for p in [out/archive.name,out/'verification.json']));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
