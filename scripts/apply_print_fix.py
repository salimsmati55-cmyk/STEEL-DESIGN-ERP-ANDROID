from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

# Replace the original popup helper with an in-app preview overlay.
a = s.index("function sdPrintWindow(title,body,css){")
b = s.index("function printBON(j){", a)
helper = r'''function sdClosePrintPreview(){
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
 const frame=document.createElement("iframe");frame.title=title||"معاينة الطباعة";frame.style.cssText="border:0;background:#fff;display:block;flex:1;width:100%;min-height:0";frame.setAttribute("sandbox","allow-same-origin allow-scripts allow-modals");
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
s = s[:a] + helper + s[b:]

# Convert the custom OF print page to use the same overlay.
a = s.index("function printOF(j){")
b = s.index('document.querySelectorAll("nav button")', a)
of = s[a:b]
lines = of.splitlines(True)
lines = [line for line in lines if 'const w=window.open' not in line]
of = ''.join(lines)
if 'w.document.write(' not in of or 'w.document.close();' not in of:
    raise SystemExit("Original OF popup code was not found")
of = of.replace('w.document.write(', 'sdOpenPrintPreview(', 1)
of = of.replace('w.document.close();', '', 1)
of = of.replace('setTimeout(()=>window.print(),180)', '', 1)
of = of.replace('function sdReturnToApp(){try{if(window.opener&&!window.opener.closed){window.opener.focus();window.close()}else{window.close()}}catch(e){}setTimeout(function(){if(!window.closed){try{history.back()}catch(e){}}},250)}',
                'function sdReturnToApp(){try{parent.sdClosePrintPreview()}catch(e){}}', 1)
# Add the title argument to the final sdOpenPrintPreview call.
end_fn = of.rfind('}')
end_call = of.rfind(');', 0, end_fn)
if end_call < 0:
    raise SystemExit("Could not locate the end of the OF preview call")
of = of[:end_call] + ',"أمر التصنيع OF");' + of[end_call+2:]
if 'window.open(' in of or 'w.document.' in of:
    raise SystemExit("OF still contains external popup printing")
s = s[:a] + of + s[b:]

s = s.replace("STEEL DESIGN ERP V11.5.0", "STEEL DESIGN ERP V11.5.1", 1)
if "function sdOpenPrintPreview" not in s or "sdPrintPreviewLayer" not in s:
    raise SystemExit("In-app print preview insertion failed")
p.write_text(s, encoding="utf-8")
print("PASS: OF, BON CLIENT, and labels use the in-app print preview.")
