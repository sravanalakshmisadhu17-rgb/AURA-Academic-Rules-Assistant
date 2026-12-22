const $ = id => document.getElementById(id);
const messages = $('messages');
function addMessage(text, who='assistant', sources=[]) {
  const wrap=document.createElement('div'); wrap.className=`message ${who}`;
  const bubble=document.createElement('div'); bubble.className='bubble'; bubble.textContent=text;
  if(sources.length){
    const list=document.createElement('div');list.className='source-list';
    const title=document.createElement('b');title.textContent='⌖  SOURCE EVIDENCE';list.appendChild(title);
    sources.forEach(s=>{const chip=document.createElement('span');chip.className='source-chip';chip.textContent=`${s.section} · PDF page ${s.page}`;list.appendChild(chip)});
    bubble.appendChild(list);
  }
  wrap.appendChild(bubble);messages.appendChild(wrap);messages.scrollTop=messages.scrollHeight;return wrap;
}
async function refreshStatus(){
 try{const r=await fetch('/api/status');const d=await r.json();$('sideStatus').textContent=d.status==='online'?'Online · Ready':'Offline';$('chunkCount').textContent=d.indexed_chunks;$('pdfStatus').textContent=d.pdf_present?'Available':'Missing';}
 catch(e){$('sideStatus').textContent='API unavailable'}
}
$('askForm').addEventListener('submit',async e=>{
 e.preventDefault();const q=$('question').value.trim();if(!q)return;
 addMessage(q,'user');$('question').value='';const btn=$('sendBtn');btn.disabled=true;btn.textContent='Retrieving…';
 const loading=addMessage('Searching the indexed regulations and preparing an evidence-based response…');
 try{const r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})});const d=await r.json();loading.remove();if(!r.ok)throw new Error(d.detail||'Request failed');addMessage(d.answer,'assistant',d.sources||[]);}
 catch(err){loading.remove();addMessage(`I couldn't complete that request: ${err.message}`)}
 finally{btn.disabled=false;btn.innerHTML='Ask AURA <span>↗</span>'}
});
document.querySelectorAll('.suggestions button').forEach(b=>b.addEventListener('click',()=>{$('question').value=b.textContent;$('askForm').requestSubmit()}));
document.querySelectorAll('.nav').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('.nav').forEach(x=>x.classList.remove('active'));b.classList.add('active');
 const chat=b.dataset.view==='chat';$('hero').classList.toggle('hidden',!chat);$('chatPanel').classList.toggle('hidden',!chat);$('insightsPanel').classList.toggle('hidden',chat);
}));
$('ingestBtn').addEventListener('click',async()=>{
 const btn=$('ingestBtn');btn.disabled=true;btn.textContent='Indexing…';$('ingestMessage').textContent='Extracting PDF text and tables, chunking pages and building the semantic index…';
 try{const r=await fetch('/api/ingest',{method:'POST'});const d=await r.json();if(!r.ok)throw new Error(d.detail);$('ingestMessage').textContent=`Success: ${d.pages_read} pages read and ${d.chunks_indexed} chunks indexed from ${d.source}.`;await refreshStatus();}
 catch(e){$('ingestMessage').textContent=`Indexing could not finish: ${e.message}`}
 finally{btn.disabled=false;btn.textContent='↻  Index regulations PDF'}
});
refreshStatus();
