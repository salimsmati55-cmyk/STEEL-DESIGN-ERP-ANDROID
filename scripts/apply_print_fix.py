from pathlib import Path
import re, sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

start = s.index("function sdPrintWindow(")
end = s.index("function printBON(", start)
replacement = r'''function sdClosePrintPreview(){
 const layer=document.getElementById("sdPrintPreviewLayer");
 if(layer){const frame=layer.querySelector("iframe");try{if(frame)frame.src="about:blank"}catch(e){}layer.remove();}
 document.body.style.overflow="";
}
function sdOpenPrintPreview(html,title){
 sdClosePrintPreview();
 const layer=document.createElement("div");layer.id="sdPrintPreviewLayer";
 layer.style.cssText="position:fixed;inset:0;z-index:2147483000;background:#e9eef4;display:flex;flex-direction:column;direction:rtl";
 const bar=document.createElement("div");bar.style.cssText="flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;background:#153451;color:#fff;font:700 14px Tahoma,Arial,sans-serif;box-shadow:0 2px 8px #0002";
 const label=document.createElement("span");label.textContent=title||"معاينة الطباعة";
 const controls=document.createElement("div");controls.style.cssText="display:flex;gap:7px";
 const printBtn=document.createElement("button");printBtn.type="button";printBtn.textContent="طباعة";printBtn.style.cssText="border:0;border-radius:8px;padding:10px 14px;background:#dcecff;color:#153451;font-weight:800";
 const closeBtn=document.createElement("button");closeBtn.type="button";closeBtn.textContent="إغلاق والعودة للتطبيق";closeBtn.style.cssText="border:0;border-radius:8px;padding:10px 12px;background:#fff;color:#153451;font-weight:800";closeBtn.onclick=sdClosePrintPreview;
 controls.append(printBtn,closeBtn);bar.append(label,controls);
 const frame=document.createElement("iframe");frame.title=title||"معاينة الطباعة";frame.style.cssText="border:0;background:#fff;display:block;flex:1;width:100%;min-height:0";frame.setAttribute("sandbox","allow-same-origin allow-scripts allow-modals allow-popups");
 layer.append(bar,frame);document.body.appendChild(layer);document.body.style.overflow="hidden";
 printBtn.onclick=()=>{try{frame.contentWindow.focus();frame.contentWindow.print()}catch(e){alert("تعذر تشغيل الطباعة. استخدم زر الطباعة في المعاينة.")}};
 window.addEventListener("keydown",function onEsc(e){if(e.key==="Escape"&&document.getElementById("sdPrintPreviewLayer")){sdClosePrintPreview();window.removeEventListener("keydown",onEsc)}});
 frame.srcdoc=html;
 frame.addEventListener("load",()=>{try{frame.contentWindow.sdReturnToApp=sdClosePrintPreview;setTimeout(()=>{try{frame.contentWindow.focus();frame.contentWindow.print()}catch(e){}},450)}catch(e){}},{once:true});
}
function sdPrintWindow(title,body,css){
 const returnBar='<div class="sd-print-toolbar"><span>معاينة الطباعة</span><button type="button" onclick="sdReturnToApp()">إغلاق والعودة إلى التطبيق</button></div>';
 const returnStyle='.sd-print-toolbar{position:sticky;top:0;z-index:99999;display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;background:#153451;color:#fff;font:bold 14px Tahoma,Arial,sans-serif;direction:rtl}.sd-print-toolbar button{border:0;border-radius:8px;padding:10px 13px;background:#fff;color:#153451;font-weight:800;font-size:13px}@media print{.sd-print-toolbar{display:none!important}}';
 const returnScript='function sdReturnToApp(){try{parent.sdClosePrintPreview()}catch(e){}}';
 const html='<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+css+returnStyle+'</style></head><body>'+returnBar+body+'<script>'+returnScript+'<\\/script></body></html>';
 sdOpenPrintPreview(html,title);
}
'''
s = s[:start] + replacement + s[end:]

start = s.index("function printOF(j){")
end = s.index('document.querySelectorAll("nav button")', start)
block = s[start:end]
block, n = re.subn(r'^\s*const w=window\.open\("","_blank"\);if\(!w\)\{alert\("اسمح بالنوافذ المنبثقة للطباعة"\);return\}\s*', '\n', block, count=1, flags=re.M)
if n != 1: raise SystemExit("Could not remove the OF popup creation.")
block, n = re.subn(r'\bw\.document\.write\(' + chr(96), 'sdOpenPrintPreview(' + chr(96), block, count=1)
if n != 1: raise SystemExit("Could not route OF into the in-app preview.")
script_start = block.index("<script>")
script_end = block.index("<\\/script>", script_start)
inner = """function sdReturnToApp(){try{parent.sdClosePrintPreview()}catch(e){}}
window.onload=async()=>{const imgs=[...document.images];await Promise.all(imgs.map(im=>im.complete?Promise.resolve():new Promise(r=>{im.onload=r;im.onerror=r})));const page=document.getElementById('page'),fit=document.getElementById('fit');const ratio=Math.min(1,(page.clientHeight-2)/fit.scrollHeight);fit.style.transform='scale('+ratio+')'};"""
block = block[:script_start+len("<script>")] + inner + block[script_end:]
block, n = re.subn(r'`\);\s*w\.document\.close\(\);\s*\}\s*
if n != 1: raise SystemExit("Could not finish OF in-app preview conversion.")
s = s[:start] + block + s[end:]
s = s.replace("V11.5.0", "V11.5.1")
if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("Print preview patch verification failed.")
if 'const w=window.open' in s[s.index("function printOF(j){"):s.index('document.querySelectorAll("nav button")')]:
    raise SystemExit("OF still uses a separate popup.")
p.write_text(s, encoding="utf-8")
print("PASS: V11.5.1 in-app print preview installed.")
, '`, "أمر التصنيع OF");\n}\n', block, count=1)
if n != 1: raise SystemExit("Could not finish OF in-app preview conversion.")
s = s[:start] + block + s[end:]
s = s.replace("V11.5.0", "V11.5.1")
if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("Print preview patch verification failed.")
if 'const w=window.open' in s[s.index("function printOF(j){"):s.index('document.querySelectorAll("nav button")')]:
    raise SystemExit("OF still uses a separate popup.")
p.write_text(s, encoding="utf-8")
print("PASS: V11.5.1 in-app print preview installed.")
