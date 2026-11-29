from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

start = s.index("function sdPrintWindow(title,body,css){")
end = s.index("function printBON(j){", start)
preview = r'''function sdClosePrintPreview(){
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
 frame.setAttribute("sandbox","allow-same-origin allow-scripts allow-modals");
 layer.append(bar,frame);document.body.appendChild(layer);document.body.style.overflow="hidden";
 const doPrint=()=>{try{frame.contentWindow.focus();frame.contentWindow.print()}catch(e){}};
 printBtn.onclick=doPrint;
 window.addEventListener("keydown",function onEsc(e){if(e.key==="Escape"&&document.getElementById("sdPrintPreviewLayer")){sdClosePrintPreview();window.removeEventListener("keydown",onEsc)}});
 frame.addEventListener("load",()=>{try{frame.contentWindow.sdReturnToApp=sdClosePrintPreview}catch(e){}setTimeout(doPrint,450)},{once:true});
 frame.srcdoc=html;
}
function sdPrintWindow(title,body,css){
 const html='<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+title+'</title><style>'+css+'</style></head><body>'+body+'</body></html>';
 sdOpenPrintPreview(html,title);
}
'''
s = s[:start] + preview + s[end:]

of_start = s.index("function printOF(j){")
open_line = ' const w=window.open("","_blank");if(!w){alert("اسمح بالنوافذ المنبثقة للطباعة");return}\n'
if open_line not in s[of_start:]:
    raise SystemExit("Could not locate the original OF popup line.")
s = s[:of_start] + s[of_start:].replace(open_line, "", 1)

of_start = s.index("function printOF(j){")
write = " w.document.write("
if write not in s[of_start:]:
    raise SystemExit("Could not locate OF document.write.")
s = s[:of_start] + s[of_start:].replace(write, ' sdOpenPrintPreview(', 1)

of_start = s.index("function printOF(j){")
auto = "setTimeout(()=>window.print(),180)"
if auto not in s[of_start:]:
    raise SystemExit("Could not locate OF auto-print call.")
s = s[:of_start] + s[of_start:].replace(auto, "", 1)

of_start = s.index("function printOF(j){")
close = 'w.document.close();'
if close not in s[of_start:]:
    raise SystemExit("Could not locate OF document.close.")
s = s[:of_start] + s[of_start:].replace(close, '"أمر التصنيع OF");', 1)

s = s.replace("STEEL DESIGN ERP V11.5.0", "STEEL DESIGN ERP V11.5.1", 1)
if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("Print preview helper verification failed.")
of_end = s.index('document.querySelectorAll("nav button")', of_start)
of = s[of_start:of_end]
if 'window.open(' in of or 'w.document.' in of:
    raise SystemExit("OF still uses an external popup.")
p.write_text(s, encoding="utf-8")
print("PASS: BON CLIENT, labels, and OF use the in-app print preview.")
