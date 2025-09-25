document.addEventListener('DOMContentLoaded', ()=>{
  // tags input for skills
  const skillsInput = document.getElementById('skills_input');
  const skillsContainer = document.getElementById('skills_container');
  if(skillsInput){
    skillsInput.addEventListener('keypress', (e)=>{
      if(e.key === 'Enter' && skillsInput.value.trim()){
        e.preventDefault(); addTag(skillsInput.value.trim()); skillsInput.value='';
      }
    });
  }
  function addTag(text){
    const span = document.createElement('span'); span.className='tag'; span.textContent=text;
    const input = document.createElement('input'); input.type='hidden'; input.name='skills'; input.value=text;
    const rem = document.createElement('button'); rem.type='button'; rem.className='tag-remove'; rem.textContent='x';
    const wrapper = document.createElement('div'); wrapper.style.display='inline-flex'; wrapper.style.alignItems='center'; wrapper.style.gap='8px';
    wrapper.appendChild(span); wrapper.appendChild(input); wrapper.appendChild(rem);
    skillsContainer.appendChild(wrapper);
    rem.addEventListener('click', ()=> wrapper.remove());
  }

  // generic helper to wire add-on-enter tagging fields
  function wireTagInput(inputId, containerId, hiddenName){
    const inp = document.getElementById(inputId);
    const cont = document.getElementById(containerId);
    if(!inp || !cont) return;
    inp.addEventListener('keypress', (e)=>{
      if(e.key === 'Enter' && inp.value.trim()){
        e.preventDefault(); const v = inp.value.trim(); inp.value='';
        const span = document.createElement('span'); span.className='tag'; span.textContent=v;
        const hidden = document.createElement('input'); hidden.type='hidden'; hidden.name = hiddenName; hidden.value = v;
        const rem = document.createElement('button'); rem.type='button'; rem.className='tag-remove'; rem.textContent='x';
        const wrapper = document.createElement('div'); wrapper.style.display='inline-flex'; wrapper.style.alignItems='center'; wrapper.style.gap='8px';
        wrapper.appendChild(span); wrapper.appendChild(hidden); wrapper.appendChild(rem);
        cont.appendChild(wrapper);
        rem.addEventListener('click', ()=>{ wrapper.remove(); });
      }
    });
  }

  // wire multiple tag inputs
  wireTagInput('courses_input', 'courses_container', 'courses');
  wireTagInput('langs_input', 'langs_container', 'programming_languages');
  wireTagInput('tools_input', 'tools_container', 'tools');
  wireTagInput('frameworks_input', 'frameworks_container', 'frameworks');
  wireTagInput('apis_input', 'apis_container', 'apis');

  // internships/workshops list
  const addInternBtn = document.getElementById('add_internship');
  const internshipsList = document.getElementById('internships_list');
  if(addInternBtn){
    addInternBtn.addEventListener('click', ()=>{
      const idx = internshipsList.children.length;
      const div = document.createElement('div'); div.className='field';
      div.innerHTML = `<input class="input" name="intern_title_${idx}" placeholder="Internship / Workshop title" /><input class="input" name="intern_org_${idx}" placeholder="Organization" style="margin-top:6px" /><input class="input" name="intern_duration_${idx}" placeholder="Duration" style="margin-top:6px" /><button type="button" class="btn-remove">Remove</button>`;
      internshipsList.appendChild(div);
      div.querySelector('.btn-remove').addEventListener('click', ()=>div.remove());
    });
  }

  // awards list
  const addAwardBtn = document.getElementById('add_award');
  const awardsList = document.getElementById('awards_list');
  if(addAwardBtn){
    addAwardBtn.addEventListener('click', ()=>{
      const idx = awardsList.children.length;
      const div = document.createElement('div'); div.className='field';
      div.innerHTML = `<input class="input" name="award_${idx}" placeholder="Award / Hackathon" /><button type="button" class="btn-remove">Remove</button>`;
      awardsList.appendChild(div);
      div.querySelector('.btn-remove').addEventListener('click', ()=>div.remove());
    });
  }

  // dynamic certifications
  const addCertBtn = document.getElementById('add_cert');
  const certsList = document.getElementById('certs_list');
  if(addCertBtn){
    addCertBtn.addEventListener('click', ()=>{
      const idx = certsList.children.length;
      const row = document.createElement('div'); row.style.display='flex'; row.style.gap='8px'; row.style.marginTop='6px';
      const inp = document.createElement('input'); inp.className='input'; inp.name=`cert_input_${idx}`; inp.placeholder='Certification title';
      const rem = document.createElement('button'); rem.type='button'; rem.className='btn-remove'; rem.textContent='Remove';
      row.appendChild(inp); row.appendChild(rem); certsList.appendChild(row);
      rem.addEventListener('click', ()=>{ row.remove(); updateCertHidden(); });
      inp.addEventListener('change', updateCertHidden);
    });
  }

  function updateCertHidden(){
    const vals = Array.from(certsList.querySelectorAll('input')).map(i=>i.value.trim()).filter(Boolean);
    let hidden = document.querySelector('input[name=certifications]');
    if(!hidden){ hidden = document.createElement('input'); hidden.type='hidden'; hidden.name='certifications'; document.getElementById('candidate_form').appendChild(hidden); }
    hidden.value = vals.join(', ');
  }

  // dynamic projects
  const addProjBtn = document.getElementById('add_project');
  const projectsList = document.getElementById('projects_list');
  if(addProjBtn){
    addProjBtn.addEventListener('click', ()=>{
      const div = document.createElement('div'); div.className='field';
      div.innerHTML = `<input class="input" name="projects" placeholder="Project title — short description" /> <button type="button" class="btn-remove">Remove</button>`
      projectsList.appendChild(div);
      div.querySelector('.btn-remove').addEventListener('click', ()=>div.remove());
    });
  }

  // ...step navigation handled later

  // drag and drop
  const dropArea = document.getElementById('drop_area');
  const fileInput = document.getElementById('resume_file');
  const dropText = document.querySelector('.drop-text');
  if(dropArea){
    ['dragenter','dragover'].forEach(e=> dropArea.addEventListener(e, (ev)=>{ ev.preventDefault(); dropArea.classList.add('dragover'); }));
    ['dragleave','drop'].forEach(e=> dropArea.addEventListener(e, (ev)=>{ ev.preventDefault(); dropArea.classList.remove('dragover'); }));
    dropArea.addEventListener('drop', (ev)=>{
      const f = ev.dataTransfer.files[0]; if(!f) return; fileInput.files = ev.dataTransfer.files; if(dropText) dropText.textContent = f.name;
    });
  }

  // Step navigation (Next / Prev)
  const steps = Array.from(document.querySelectorAll('.step'));
  let activeIndex = steps.findIndex(s=>s.classList.contains('active'));
  if(activeIndex < 0) activeIndex = 0;
  function showStep(i){ steps.forEach((s,idx)=> s.classList.toggle('active', idx===i)); }
  showStep(activeIndex);
  function updateControls(){
    const prevs = document.querySelectorAll('.btn-prev');
    prevs.forEach(p=> p.disabled = (activeIndex === 0));
  }
  updateControls();
  document.querySelectorAll('.btn-next').forEach(b=> b.addEventListener('click', ()=>{
    if(activeIndex < steps.length-1){ activeIndex++; showStep(activeIndex); updateControls(); window.scrollTo({top:0,behavior:'smooth'}); }
  }));
  document.querySelectorAll('.btn-prev').forEach(b=> b.addEventListener('click', ()=>{
    if(activeIndex > 0){ activeIndex--; showStep(activeIndex); updateControls(); window.scrollTo({top:0,behavior:'smooth'}); }
  }));

  // Top step tabs click handling
  const tabs = Array.from(document.querySelectorAll('.step-tab'));
  function updateTabs(i){ tabs.forEach((t,idx)=> t.classList.toggle('active', idx===i)); }
  updateTabs(activeIndex);
  tabs.forEach((t,idx)=> t.addEventListener('click', ()=>{ activeIndex = idx; showStep(activeIndex); updateControls(); updateTabs(activeIndex); window.scrollTo({top:0,behavior:'smooth'}); }));

  // UX: allow toggling options in multi-selects by click (no ctrl required)
  // Initialize Choices.js on selects that opt-in via `use-choices` class
  document.querySelectorAll('select.use-choices').forEach(sel=>{
    try{
      const ch = new Choices(sel, { removeItemButton: true, placeholder: true, searchEnabled: true, shouldSort: false });
      // mark as enhanced
      sel._choicesInstance = ch;
    }catch(e){ console.warn('Choices init failed', e); }
  });

  // For native multi-selects that are NOT enhanced by Choices, allow click-to-toggle
  document.querySelectorAll('select[multiple]:not(.use-choices)').forEach(sel => {
    sel.addEventListener('mousedown', function(e){
      e.preventDefault();
      const option = e.target;
      if(option.tagName.toLowerCase() === 'option'){
        option.selected = !option.selected;
        const ev = new Event('change', { bubbles: true });
        sel.dispatchEvent(ev);
      }
    });
  });
});
