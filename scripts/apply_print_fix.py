from pathlib import Path
import re, sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# Replace the complete shared print-window helper without depending on a
# brittle exact match of its historical implementation.
pattern = re.compile(r"function\s+sdPrintWindow\s*\([^)]*\)\s*\{.*?\n\}", re.S)
m = pattern.search(s)
if not m:
    raise SystemExit("sdPrintWindow function was not found in source HTML")

replacement = r'''function sdClosePrintPreview(){
 const layer=document.getElementById("sdPrintPreviewLayer");
 if(layer){const frame=layer.querySelector("iframe");try{if(frame)frame.src="about:blank"}catch(e){}layer.remove();}
 document.body.style.overflow="";
}
function sdOpenPrintPreview(html,title){
 sdClosePrintPreview();
 const layer=document.createElement("div");layer.id="sdPrintPreviewLayer";
 layer.style.cssText="position:fixed;inset:0;z-index:2147483000;background:#e9eef4;display:flex;flex-direction:column;direction:rtl";
 const bar=document.createElement("div");bar.style.cssText="flex:0 0 auto;display:flex;align-items:center;justify-content:space-between;gap:8px;padding:10px 12px;background:#153451;color:#fff;font:700 14px Tahoma,Arial,sans-serif";
 const label=document.createElement("span");label.textContent=title||"معاينة الطباعة";
 const controls=document.createElement("div");controls.style.cssText="display:flex;gap:7px";
 const printBtn=document.createElement("button");printBtn.type="button";printBtn.textContent="طباعة";printBtn.style.cssText="border:0;border-radius:8px;padding:10px 14px;background:#dcecff;color:#153451;font-weight:800";
 const closeBtn=document.createElement("button");closeBtn.type="button";closeBtn.textContent="إغلاق والعودة للتطبيق";closeBtn.style.cssText="border:0;border-radius:8px;padding:10px 12px;background:#fff;color:#153451;font-weight:800";closeBtn.onclick=sdClosePrintPreview;
 controls.append(printBtn,closeBtn);bar.append(label,controls);
 const frame=document.createElement("iframe");frame.title=title||"معاينة الطباعة";frame.style.cssText="border:0;background:#fff;display:block;flex:1;width:100%;min-height:0";
 layer.append(bar,frame);document.body.appendChild(layer);document.body.style.overflow="hidden";
 printBtn.onclick=()=>{try{frame.contentWindow.focus();frame.contentWindow.print()}catch(e){alert("تعذر تشغيل الطباعة. استخدم زر الطباعة في المعاينة.")}};
 frame.srcdoc=html;
 window.addEventListener("keydown",function onEsc(e){if(e.key==="Escape"&&document.getElementById("sdPrintPreviewLayer")){sdClosePrintPreview();window.removeEventListener("keydown",onEsc)}});
}
function sdPrintWindow(title,body,css){
 const html='<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+css+'@media print{.sd-print-toolbar{display:none!important}}</style></head><body>'+body+'</body></html>';
 sdOpenPrintPreview(html,title);
}'''
s = s[:m.start()] + replacement + s[m.end():]

# Route the custom OF print document through the same in-app preview layer.
a = s.index("function printOF(j){")
b = s.index('document.querySelectorAll("nav button")', a)
of = s[a:b]
of, n = re.subn(r'const\\s+w\\s*=\\s*window\\.open\\([^;]*;\\s*if\\(!w\\)\\s*\\{[^}]*\\}\\s*', '', of, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not remove OF popup.")
of, n = re.subn(r'\\bw\\.document\\.write\\(', 'sdOpenPrintPreview(', of, count=1)
if n != 1:
    raise SystemExit("Could not redirect OF document.write.")
of, n = re.subn(r'function sdReturnToApp\\(\\)\\s*\\{.*?\\}', 'function sdReturnToApp(){try{parent.sdClosePrintPreview()}catch(e){}}', of, count=1, flags=re.S)
if n != 1:
    raise SystemExit("Could not redirect OF return button.")
of = of.replace("setTimeout(()=>window.print(),180)", "", 1)
of, n = re.subn(r'\\);\\s*w\\.document\\.close\\(\\);\\s*\\}\\s*if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("In-app print preview insertion failed")
if "V11.5.1" not in s:
    s = s.replace("V11.5.0", "V11.5.1")
p.write_text(s, encoding="utf-8")
print("PASS: robust in-app print preview installed.")
, ',"أمر التصنيع OF");\\n}\\n', of, count=1)
if n != 1:
    raise SystemExit("Could not finish OF preview conversion.")
s = s[:a] + of + s[b:]

# The shared preview is used by OF, BON CLIENT and label printing.
if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("In-app print preview insertion failed")
if "V11.5.1" not in s:
    s = s.replace("V11.5.0", "V11.5.1")
p.write_text(s, encoding="utf-8")
print("PASS: robust in-app print preview installed.")
