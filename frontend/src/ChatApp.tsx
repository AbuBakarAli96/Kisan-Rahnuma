import {lazy,Suspense,useEffect,useRef,useState} from 'react';
import {ArrowUp,ArrowUpRight,BookOpen,ChevronDown,Leaf,Menu,Plus,ShieldCheck,Sprout,Wheat,X,LoaderCircle,MessageCircle,AlertCircle,UserRound,LayoutDashboard,Table2,ChartNoAxesCombined,Brain,Info} from 'lucide-react';
import {api,chatApi,type ChatResponse} from './api/client';
import type {Page} from './DataPages';
const DataPages=lazy(()=>import('./DataPages'));
const links:[Page,string,typeof MessageCircle][]=[['chat','Ask assistant',MessageCircle],['overview','Overview',LayoutDashboard],['explore','Explore data',Table2],['insights','EDA & insights',ChartNoAxesCombined],['predictions','Predictions',Brain],['about','About',Info]];

type Message={id:number;role:'user'|'assistant';text:string;response?:ChatResponse;error?:boolean};
const crops=[
 {crop:'Wheat',detail:'Leaves, growth & water',icon:Wheat},
 {crop:'Rice',detail:'Growth, water & disease',icon:Sprout},
 {crop:'Cotton',detail:'Pests, bolls & crop care',icon:Leaf},
];
type GreetingPeriod='morning'|'afternoon'|'evening'|'night';
function greetingPeriod(now:Date):GreetingPeriod{
 const hour=now.getHours();
 return hour>=5&&hour<12?'morning':hour>=12&&hour<17?'afternoon':hour>=17&&hour<22?'evening':'night';
}
const welcomeQuestions=['How can I help you?','What can I help you with today?','How are your crops doing?','What would you like to check on your farm?'];
function welcomeGreeting(now:Date,variant:number){
 const greeting={morning:'Good morning!',afternoon:'Good afternoon!',evening:'Good evening!',night:'Hello!'}[greetingPeriod(now)];
 return {greeting,question:welcomeQuestions[variant%welcomeQuestions.length]};
}
function Answer({r,onChoice,active}:{r:ChatResponse;onChoice:(s:string)=>void;active:boolean}){
 const [expanded,setExpanded]=useState(false);
 return <div className="answer">
  {r.issue&&<div className="issue"><Sprout size={16}/> {r.response_kind==='calculation'?'Calculation:':r.response_kind==='triage'?'Guidance:':'Possible issue:'} <strong>{r.issue}</strong></div>}
  <p>{r.message}</p>
  {r.steps.length>0&&<><h3>What you can do</h3><ol className="steps">{r.steps.map((step,i)=><li key={i}><span>{step.text} <a className="source-ref" href={r.sources.find(s=>s.id===step.source_id)?.url} target="_blank" rel="noreferrer" aria-label={'Source '+(r.sources.findIndex(s=>s.id===step.source_id)+1)}>[{r.sources.findIndex(s=>s.id===step.source_id)+1}]</a></span></li>)}</ol></>}
  {r.follow_up&&<div className="followup"><MessageCircle size={17}/><span><strong>To tailor this advice:</strong> {r.follow_up}</span></div>}
  {active&&r.choices.length>0&&<div className="choices">{r.choices.map(c=><button key={c} onClick={()=>onChoice(c)}>{c}<ArrowUpRight size={13}/></button>)}</div>}
  {r.sources.length>0&&<div className="evidence"><button className="sources-toggle" aria-expanded={expanded} onClick={()=>setExpanded(x=>!x)}><BookOpen size={16}/> {r.sources.length} agricultural {r.sources.length===1?'source':'sources'}<ChevronDown size={16} className={expanded?'turned':''}/></button>{expanded&&<div className="source-list">{r.sources.map((s,i)=><a key={s.id||i} href={s.url} target="_blank" rel="noreferrer"><span className="source-index">{i+1}</span><span><strong>{s.title}</strong><small>{s.publisher||'Agricultural reference'}{''}</small><small>{s.text}</small></span><ArrowUpRight size={15}/></a>)}</div>}</div>}

 </div>;
}
export default function ChatApp(){
 const [page,setPage]=useState<Page>('chat'),[dashboardOpen,setDashboardOpen]=useState(false);
 const welcomeVariant=useRef(0);
 const [welcome,setWelcome]=useState(()=>welcomeGreeting(new Date(),0));
 function navigate(p:Page){setPage(p);if(p!=='chat')setDashboardOpen(true);setMobile(false)}
 const [messages,setMessages]=useState<Message[]>([]),[draft,setDraft]=useState(''),[busy,setBusy]=useState(false),[connection,setConnection]=useState<'checking'|'ready'|'offline'>('checking'),[mobile,setMobile]=useState(false);
 const [crop,setCrop]=useState<string|null>(null),[previous,setPrevious]=useState<string|null>(null);
 const abort=useRef<AbortController|null>(null),seq=useRef(0),bottom=useRef<HTMLDivElement>(null),input=useRef<HTMLTextAreaElement>(null);
 useEffect(()=>{const controller=new AbortController();const check=()=>api.health(controller.signal).then(x=>setConnection(x.status==='ready'?'ready':'offline')).catch(()=>{if(!controller.signal.aborted)setConnection('offline')});check();const id=setInterval(check,15000);return()=>{controller.abort();clearInterval(id)}},[]);
 useEffect(()=>{const last=bottom.current?.parentElement?.querySelector('article.message:last-of-type');if(last)last.scrollIntoView({behavior:'auto',block:busy?'end':'start'})},[messages,busy]);
 function reset(){setPage('chat');setDashboardOpen(false);setWelcome(welcomeGreeting(new Date(),++welcomeVariant.current));abort.current?.abort();abort.current=null;setMessages([]);setDraft('');setCrop(null);setPrevious(null);setBusy(false);setMobile(false);input.current?.focus()}
 async function send(value:string){
  const query=value.trim();if(!query||busy||abort.current||query.length>800)return;
  const controller=new AbortController();abort.current=controller;setDraft('');setMessages(m=>[...m,{id:++seq.current,role:'user',text:query}]);setBusy(true);setMobile(false);
  try{const r=await chatApi({query,crop_context:crop,previous_question:previous,greeting_period:greetingPeriod(new Date())},controller.signal);if(controller.signal.aborted)return;setCrop(r.crop);setPrevious(r.context_query);setMessages(m=>[...m,{id:++seq.current,role:'assistant',text:r.message,response:r}]);setConnection('ready')}
  catch(e){if(!controller.signal.aborted){setDraft(query);setMessages(m=>[...m,{id:++seq.current,role:'assistant',text:e instanceof Error?e.message:'Could not get an answer. Try again.',error:true}]);}}
  finally{if(abort.current===controller){abort.current=null;setBusy(false);input.current?.focus()}}
 }
 return <div className="app">
  {mobile&&<button className="scrim" aria-label="Close menu" onClick={()=>setMobile(false)}/>}
  <aside className={'sidebar '+(mobile?'open':'')}>
   <div className="brand"><div className="logo"><Sprout size={26} strokeWidth={1.8}/></div><div><strong>Kisan Rahnuma</strong><small>Farmer's AI adviser</small></div><button className="mobile-close" aria-label="Close menu" onClick={()=>setMobile(false)}><X/></button></div>
   <button className="new-chat" onClick={reset}><Plus size={19}/> New conversation</button>
   <nav className="side-nav" aria-label="Main navigation">
    <button aria-current={page==='chat'?'page':undefined} className={page==='chat'?'active':''} onClick={()=>navigate('chat')}><MessageCircle size={18}/>Ask assistant</button>
    <button className={'dashboard-toggle '+(page!=='chat'?'dashboard-current':'')} aria-expanded={dashboardOpen} aria-controls="project-dashboard-nav" onClick={()=>setDashboardOpen(v=>!v)}><LayoutDashboard size={18}/><span>Project dashboard</span><ChevronDown size={15} className={dashboardOpen?'turned':''}/></button>
    {dashboardOpen&&<div id="project-dashboard-nav" className="dashboard-nav">{links.slice(1).map(([id,label,Icon])=><button key={id} aria-current={page===id?'page':undefined} className={page===id?'active':''} onClick={()=>navigate(id)}><Icon size={17}/>{label}</button>)}</div>}
   </nav>
   <div className="side-bottom"><div className="connection"><span className={'dot '+connection}/>{connection==='ready'?'Assistant ready':connection==='checking'?'Connecting…':'Backend unavailable'}</div><div className="privacy"><ShieldCheck size={16}/><span>Local processing. No account or database.</span></div></div>
  </aside>
  <main className="chat" style={page==='chat'?undefined:{display:'none'}}>
   <header className="topbar"><div className="header-left"><button className="menu" aria-label="Open menu" onClick={()=>setMobile(true)}><Menu size={23}/></button><span className="header-logo"><Sprout size={21}/></span><div><strong>Farm adviser</strong><small>{crop?'Talking about '+crop:'Ask about your crop'}</small></div></div><button className="header-new" onClick={reset} title="New conversation" aria-label="New conversation"><Plus size={20}/></button></header>
   <div className="conversation" aria-live="polite">
   {messages.length===0?<section className="welcome">
    <div className="welcome-mark"><Sprout size={43} strokeWidth={1.5}/></div>
    <h1><span className="welcome-greeting">{welcome.greeting}</span> {welcome.question}</h1>
    <p>Choose your crop or describe what is happening in your field. You can write in rough English or common Roman Urdu terms.</p>
    <div className="example-list">{crops.map(({crop,detail,icon:Icon})=><button key={crop} onClick={()=>send(crop)}><span className="example-icon"><Icon size={22} strokeWidth={1.8}/></span><span><strong>{crop}</strong><small>{detail}</small></span><ArrowUpRight size={17} className="example-arrow"/></button>)}</div>
   </section>:<div className="transcript">{messages.map(m=><article key={m.id} className={'message '+m.role}><div className="avatar">{m.role==='assistant'?<Sprout size={21}/>:<UserRound size={19} aria-hidden="true"/>}</div><div className="message-body"><span className="speaker">{m.role==='assistant'?'Kisan Rahnuma':'You'}</span>{m.response?<Answer r={m.response} onChoice={send} active={!busy&&messages[messages.length-1]?.id===m.id}/>:<p className={m.error?'error':''}>{m.error&&<AlertCircle size={17}/>} {m.text}</p>}</div></article>)}{busy&&<article className="message assistant"><div className="avatar"><Sprout size={21}/></div><div className="message-body"><span className="speaker">Kisan Rahnuma</span><div className="thinking"><LoaderCircle size={18}/> Looking for relevant guidance…</div></div></article>}<div ref={bottom}/></div>}
   </div>
   <div className="composer-area"><div className="composer-wrap">
    <form className="composer" onSubmit={e=>{e.preventDefault();send(draft)}}>
     <textarea ref={input} value={draft} maxLength={800} rows={2} aria-label="Write your farming question" placeholder="Write your farming question here…" onChange={e=>setDraft(e.target.value)} onKeyDown={e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send(draft)}}}/>
     <button type="submit" className="send" disabled={busy||!draft.trim()} aria-label="Send question">{busy?<LoaderCircle size={23} className="spin"/>:<ArrowUp size={23}/>}</button>
    </form><div className="composer-footer"><span><ShieldCheck size={14}/> Source-based advice. Confirm treatments with a local specialist.</span><span>{draft.length}/800</span></div>
   </div></div>
  </main>
 {page!=='chat'&&<main className="data-main"><header className="topbar"><div className="header-left"><button className="menu" aria-label="Open menu" onClick={()=>setMobile(true)}><Menu size={23}/></button><span className="header-logo"><Sprout size={21}/></span><div><strong>{links.find(l=>l[0]===page)?.[1]}</strong><small>Kisan Rahnuma • IDS semester edition</small></div></div><button className="secondary-btn" onClick={()=>navigate('chat')}><MessageCircle size={17}/> Ask assistant</button></header><Suspense fallback={<div className="empty-state">Loading page…</div>}><DataPages key={page} page={page}/></Suspense></main>}
 </div>
}
