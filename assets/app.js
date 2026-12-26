(function(){
  "use strict";
  function $(id){return document.getElementById(id);}
  function num(id){var el=$(id); if(!el) return NaN; var v=parseFloat(el.value); return isFinite(v)?v:NaN;}
  function fmt(n,d){return n.toLocaleString("en-US",{maximumFractionDigits:d===undefined?0:d,minimumFractionDigits:d===undefined?0:d});}
  function money(n){return "$"+fmt(Math.round(n/10)*10);}
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}

  // County jump
  var jump=$("county-jump");
  if(jump){jump.addEventListener("submit",function(ev){ev.preventDefault();var v=$("county-select").value; if(v){window.location.href=v;}});}

  // County filter
  var cf=$("county-filter"), grid=$("county-grid");
  if(cf&&grid){cf.addEventListener("input",function(){
    var q=cf.value.trim().toLowerCase(), shown=0;
    grid.querySelectorAll(".county-card").forEach(function(c){var ok=!q||c.getAttribute("data-county").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("county-empty").hidden=shown>0;
  });}

  // Listing filter
  var lf=$("listing-filter"), lg=$("listing-grid");
  if(lf&&lg){lf.addEventListener("input",function(){
    var q=lf.value.trim().toLowerCase(), shown=0;
    lg.querySelectorAll(".listing").forEach(function(c){var ok=!q||c.getAttribute("data-search").indexOf(q)!==-1; c.hidden=!ok; if(ok) shown++;});
    $("listing-empty").hidden=shown>0;
  });}


  // Rescreening cost estimator
  var JOBS={
    panels:{label:"1–2 torn or damaged panels", r:[100,300]},
    side:{label:"single side / elevation rescreen", r:[350,900]},
    small:{label:"full rescreen, small cage", r:[1200,2200]},
    average:{label:"full rescreen, average cage", r:[1800,3200]},
    large:{label:"full rescreen, large cage", r:[2800,4800]},
    twostory:{label:"full rescreen, two-story cage", r:[3500,6500]}
  };
  var MESH={
    standard:{label:"Standard fiberglass (Phifer 18×14)", m:1, add:[0,0]},
    noseeum:{label:"20×20 No-See-Um", m:1.10, add:[0,0]},
    pet:{label:"Pet-resistant screen", m:1.30, add:[0,0]},
    "super":{label:"Polyester Super Screen", m:1.40, add:[0,0]},
    glass:{label:"Florida Glass lower panels", m:1, add:[500,1500]}
  };
  var ef=$("est-form");
  function renderEst(){
    var out=$("est-result"); if(!out) return;
    var job=JOBS[$("est-job").value], mesh=MESH[$("est-mesh").value], door=$("est-door").checked;
    var baseLo=job.r[0], baseHi=job.r[1];
    var meshLo=Math.round(baseLo*mesh.m)+mesh.add[0], meshHi=Math.round(baseHi*mesh.m)+mesh.add[1];
    var rows='<tr><td>Base: '+esc(job.label)+'<br><small class="muted">Labor and standard screen</small></td><td>'+money(baseLo)+' – '+money(baseHi)+'</td></tr>';
    if(mesh.m!==1){rows+='<tr><td>'+esc(mesh.label)+' upgrade<br><small class="muted">About '+Math.round((mesh.m-1)*100)+'% over standard mesh</small></td><td>+ '+money(meshLo-baseLo)+' – '+money(meshHi-baseHi)+'</td></tr>';}
    if(mesh.add[1]){rows+='<tr><td>Florida Glass lower panels<br><small class="muted">Added to screened upper panels; depends on how many lower panels</small></td><td>+ '+money(mesh.add[0])+' – '+money(mesh.add[1])+'</td></tr>';}
    var lo=meshLo, hi=meshHi;
    if(door){rows+='<tr><td>Screen door rehang, closer, or latch<br><small class="muted">Keeps a pool-barrier door self-closing and self-latching</small></td><td>+ '+money(85)+' – '+money(275)+'</td></tr>'; lo+=85; hi+=275;}
    out.innerHTML='<h3>Estimated 2026 Florida cost</h3><div class="big range">'+money(lo)+' – '+money(hi)+'</div>'+
      '<p class="small muted">'+esc(job.label.charAt(0).toUpperCase()+job.label.slice(1))+' with '+esc(mesh.label)+(door?', plus screen door work':'')+'.</p>'+
      '<table class="breakdown"><thead><tr><th>Item</th><th>Estimate</th></tr></thead><tbody>'+rows+'</tbody><tfoot><tr><td>Estimated total</td><td>'+money(lo)+' – '+money(hi)+'</td></tr></tfoot></table>'+
      '<div class="reminder"><strong>Permit &amp; code reminder:</strong> replacing screen and spline on an existing frame usually does not need a permit in most Florida counties, but frame, beam, roof, or rebuild work usually does, and rules vary by county and city. Check with your local building department. If your cage is the pool safety barrier, make sure screen doors still close and latch by themselves. See our <a href="/guides/#rescreen-permit">permit guide</a> and <a href="/guides/#pool-safety-act">pool safety guide</a>.</div>';
  }
  if(ef){
    ef.addEventListener("submit",function(ev){ev.preventDefault();renderEst();});
    ["est-job","est-mesh","est-door"].forEach(function(id){var el=$(id); if(el) el.addEventListener("change",renderEst);});
    renderEst();
  }

  // DIY mesh & repair material finder
  var NEEDS={
    patch:{title:"Single panel patch / small tear", spec:"For a small hole, a self-adhesive fiberglass screen patch or a small piece of matching 18×14 fiberglass screen. For a tear across a panel, replacing the whole panel with new screen and spline usually looks and lasts better.", tip:"Patch kits are quick, but Florida UV makes patch adhesive fail sooner than a properly splined panel. Match the mesh color (charcoal is common) so the repair blends in.", q:"fiberglass screen repair patch kit"},
    "roll-standard":{title:"Full DIY panel roll – Phifer 18×14 fiberglass", spec:"Standard 18×14 fiberglass insect screen in a roll wide enough for your largest panel (common widths include 36, 48, 60, and 72 inches). Measure each panel opening and add a few inches on every side for the spline groove.", tip:"Standard fiberglass is the most common Florida pool cage screen. Replace brittle or shrunken spline at the same time, or the new panel can loosen and blow out in summer storms.", q:"Phifer 18x14 fiberglass pool screen roll"},
    "roll-noseeum":{title:"Full DIY panel roll – 20×20 No-See-Um", spec:"Tighter 20×20 mesh screen that blocks tiny biting midges (no-see-ums), fine debris, and more pollen. Choose a roll width that covers your largest panel plus spline allowance.", tip:"No-see-um screen is popular near lakes, canals, and wetlands. The tighter weave lets slightly less breeze through, so some owners use it only on sides facing water or woods.", q:"20x20 no see um screen roll"},
    "roll-pet":{title:"Full DIY panel roll – pet-resistant", spec:"Heavy-duty pet-resistant screen with thicker strands that resist claws and pushing. It is stiffer than standard fiberglass, so use the spline size recommended for pet screen.", tip:"Pet screen is most useful on lower panels where dogs and cats reach. Many Florida owners mix pet screen below with standard or no-see-um screen above.", q:"pet resistant screen roll"},
    spline:{title:"Spline & spline roller tool kit", spec:"Screen spline (vinyl cord) sized to your frame's groove, commonly around 0.140 to 0.175 inch for pool cages, plus a spline roller with convex and concave wheels and a utility knife.", tip:"Spline shrinks and hardens in Florida sun. If old spline pulls out easily or looks cracked, replace it rather than reusing it. Measure a piece of old spline or the groove before buying.", q:"screen spline roller tool kit"},
    closer:{title:"Self-closing pool-barrier screen door closer / latch", spec:"A screen door closer (pneumatic or spring) and a self-latching screen door latch or handle kit that fit your door thickness and swing direction.", tip:"If your pool cage is the safety barrier, Florida rules call for doors that open outward away from the pool and close and latch by themselves. Test each door after installing: open it a few inches, let go, and confirm it closes and latches alone.", q:"screen door closer self latching pool"}
  };
  var mf=$("mesh-form");
  function renderMesh(){
    var out=$("mesh-result"); if(!out) return;
    var n=NEEDS[$("mesh-need").value];
    var url="https://www.amazon.com/s?k="+encodeURIComponent(n.q)+"&tag=mefromdm-20";
    out.innerHTML='<h3>'+esc(n.title)+'</h3>'+
      '<div class="spec-block"><span class="spec-label">Typical spec</span><p>'+esc(n.spec)+'</p></div>'+
      '<div class="spec-block"><span class="spec-label">Florida lifespan tip</span><p>'+esc(n.tip)+'</p></div>'+
      '<div class="links-row"><a class="btn btn-primary btn-sm" href="'+url+'" target="_blank" rel="noopener noreferrer sponsored">Search on Amazon</a></div>'+
      '<p class="small muted" style="margin-top:.5rem"><em>Affiliate link: As an Amazon Associate I earn from qualifying purchases, at no extra cost to you.</em></p>';
  }
  if(mf){mf.addEventListener("submit",function(ev){ev.preventDefault();renderMesh();}); $("mesh-need").addEventListener("change",renderMesh); renderMesh();}

  // Quote request form: build a pre-filled mailto: email locally (no third-party form service)
  function qval(form,name){var el=form.elements[name]; return el?String(el.value||"").trim():"";}
  function copyText(text,done,fallbackBox){
    function fallback(){
      var ta=fallbackBox;
      if(ta){ta.hidden=false; ta.value=text; ta.focus(); ta.select();
        try{ if(document.execCommand("copy")){ done("Copied!"); return; } }catch(e){}
        done("Select the text below and copy it.");
      } else { done("Copying isn't available in this browser."); }
    }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){done("Copied!");},fallback);
    } else { fallback(); }
  }
  var qforms=document.querySelectorAll("form.quote-form");
  Array.prototype.forEach.call(qforms,function(form){
    form.addEventListener("submit",function(ev){
      ev.preventDefault();
      var missing=null;
      ["name","contact","county","service"].forEach(function(n){
        var el=form.elements[n]; if(!el) return;
        var ok=qval(form,n)!=="";
        if(el.setCustomValidity) el.setCustomValidity(ok?"":"Please fill out this field.");
        if(!ok&&!missing) missing=el;
      });
      if(missing){ if(form.reportValidity) form.reportValidity(); else missing.focus(); return; }
      var to=form.getAttribute("data-quote-to");
      var kind=form.getAttribute("data-quote-kind")||"Quote";
      var name=qval(form,"name"), contact=qval(form,"contact"), county=qval(form,"county"), service=qval(form,"service"), details=qval(form,"details");
      var subj=county+" "+kind+" Quote Request";
      var body="Hello,\n\nI would like to request a free local quote.\n\n"+
        "Name: "+name+"\n"+
        "Contact (email or phone): "+contact+"\n"+
        "County: "+county+"\n"+
        "Service needed: "+service+"\n"+
        "Project details: "+(details||"(none provided)")+"\n\n"+
        "Thank you!";
      var href="mailto:"+to+"?subject="+encodeURIComponent(subj)+"&body="+encodeURIComponent(body);
      var status=form.querySelector(".quote-status");
      if(status){
        status.innerHTML='<p>Your email app should open with your quote request pre-filled to <strong>'+esc(to)+'</strong>. Didn\'t open? <a class="quote-open-link" href="'+esc(href)+'">Open email link</a> or tap <strong>Copy request text</strong> below.</p>'+
          '<div class="quote-status-actions"><button type="button" class="btn btn-primary btn-sm quote-copy">Copy request text</button><span class="quote-copy-done" aria-live="polite"></span></div>'+
          '<textarea class="quote-copy-fallback" rows="7" readonly hidden aria-label="Quote request text"></textarea>';
        status.hidden=false;
        var btn=status.querySelector(".quote-copy");
        var full="To: "+to+"\nSubject: "+subj+"\n\n"+body;
        btn.addEventListener("click",function(){
          copyText(full,function(msg){status.querySelector(".quote-copy-done").textContent=msg;},status.querySelector(".quote-copy-fallback"));
        });
      }
      window.location.href=href;
    });
    form.addEventListener("input",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
    form.addEventListener("change",function(ev){ if(ev.target&&ev.target.setCustomValidity) ev.target.setCustomValidity(""); });
  });
})();
