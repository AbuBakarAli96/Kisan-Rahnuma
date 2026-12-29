import {useEffect,useState} from 'react';
import {BarChart,Bar,XAxis,YAxis,CartesianGrid,Tooltip,ResponsiveContainer,Legend,Cell} from 'recharts';
import {ArrowRight,BookOpen,Database,ChartNoAxesCombined,Brain,Search,LoaderCircle,ChevronLeft,ChevronRight} from 'lucide-react';
import {api,type Meta,type Filters,type Summary,type Charts,type Point,type QueryResult,type Prediction} from './api/client';

export type Page='chat'|'overview'|'explore'|'insights'|'predictions'|'about';
const int=(n:number)=>n.toLocaleString('en-US');
const pct=(n:number)=> (n*100).toFixed(1)+'%';
const msg=(e:unknown)=>e instanceof Error?e.message:'Something went wrong.';
const fresh=(source:Filters['source']):Filters=>({source,crop:'',type:'',state:''});
function Loading(){return <div className="empty-state"><LoaderCircle className="spin" size={20}/> Loading real data…</div>}
function ErrorBox({message}:{message:string}){return <div role="alert" className="error">{message}</div>}
function Select({label,value,values,onChange}:{label:string;value:string;values:string[];onChange:(s:string)=>void}){
 return <label className="field">{label}<select aria-label={label} value={value} onChange={e=>onChange(e.target.value)}><option value="">All</option>{values.map(v=><option value={v} key={v}>{v}</option>)}</select></label>
}
function FiltersBar({meta,filters,setFilters}:{meta:Meta;filters:Filters;setFilters:(f:Filters)=>void}){
 const options=filters.source==='kaggle'?meta.kaggle_options:meta;
 return <div className="filter-panel">
   <label className="field">Dataset<select aria-label="Dataset" value={filters.source} onChange={e=>setFilters(fresh(e.target.value as Filters['source']))}><option value="kaggle">Kaggle farmer Q&amp;A</option><option value="labelled">Labeled KCC (ML data)</option></select></label>
   <Select label="Crop" value={filters.crop} values={options.crops} onChange={crop=>setFilters({...filters,crop})}/>
   {filters.source==='labelled'&&<><Select label="Query category" value={filters.type} values={options.types} onChange={type=>setFilters({...filters,type})}/><Select label="State (India)" value={filters.state} values={options.states} onChange={state=>setFilters({...filters,state})}/></>}
   <button className="secondary-btn" onClick={()=>setFilters(fresh(filters.source))}>Clear filters</button>
 </div>
}
function DatasetNote({source}:{source:Filters['source']}){return <p className="dataset-note">{source==='kaggle'?'Kaggle CSV contains question and answer fields only. Crop is derived from explicit mentions; original text is withheld. Category and location are not available.':'Labeled historical Indian KCC sample used for training and testing the model. Original answers are withheld; records are not current Pakistani farm diagnoses.'}</p>}
function Kpi({label,value,detail}:{label:string;value:string|number;detail?:string}){return <div className="kpi"><span>{label}</span><strong>{value}</strong>{detail&&<small>{detail}</small>}</div>}
function Graph({title,data,horizontal=false,compare=false,note}:{title:string;data:Point[];horizontal?:boolean;compare?:boolean;note?:string}){
 const height=horizontal?Math.max(220,Math.min(420,data.length*29+40)):245;
 return <section className="data-card chart-card"><h3>{title}</h3>{note&&<p className="chart-note">{note}</p>}{data.length&&data.some(d=>d.value>0||d.answer)?<div style={{height,minWidth:0,width:'100%'}}><ResponsiveContainer width="100%" height="100%"><BarChart data={data} layout={horizontal?'vertical':'horizontal'} margin={{top:10,right:18,bottom:horizontal?4:30,left:horizontal?3:0}}>
  <CartesianGrid strokeDasharray="3 3" stroke="#e1e7de" horizontal={!horizontal} vertical={horizontal}/>
  {horizontal?<><XAxis type="number" tick={{fontSize:11}}/><YAxis type="category" dataKey="name" width={140} tick={{fontSize:11}}/></>:<><XAxis dataKey="name" tick={{fontSize:11}} interval={0} angle={data.length>5?-28:0} textAnchor={data.length>5?'end':'middle'} height={data.length>5?65:30}/><YAxis tick={{fontSize:11}} width={52}/></>}
  <Tooltip cursor={{fill:'#eef3e9'}} contentStyle={{borderRadius:10,border:'1px solid #dce6d8'}}/>
  {compare&&<Legend/>}
  <Bar isAnimationActive={false} dataKey="value" name={compare?'Question words':'Value'} fill="#397b53" radius={[4,4,0,0]}>{!compare&&data.map((d,i)=><Cell key={d.name} fill={['#397b53','#8aab71','#b68b45','#6b927d'][i%4]}/>)}</Bar>
  {compare&&<Bar isAnimationActive={false} dataKey="answer" name="Answer words" fill="#c09a54" radius={[4,4,0,0]}/>}
 </BarChart></ResponsiveContainer></div>:<div className="empty-state">No records match these filters.</div>}</section>
}
function Heatmap({charts}:{charts:Charts}){
 const crops=Array.from(new Set(charts.heatmap.map(x=>x.crop))),types=Array.from(new Set(charts.heatmap.map(x=>x.type))),max=Math.max(1,...charts.heatmap.map(x=>x.value));
 return <section className="data-card"><h3>Crop × query category</h3><p className="chart-note">Counts from actual labeled records; darker cells mean more queries.</p><div className="table-wrap"><table className="heatmap"><thead><tr><th>Crop</th>{types.map(t=><th key={t}>{t}</th>)}</tr></thead><tbody>{crops.map(c=><tr key={c}><th>{c}</th>{types.map(t=>{const n=charts.heatmap.find(x=>x.crop===c&&x.type===t)?.value||0;return <td key={t} style={{background:'rgba(45,115,72,'+(.08+.75*n/max)+')',color:n/max>.62?'white':'#274333'}}>{int(n)}</td>})}</tr>)}</tbody></table></div></section>
}
function Analytics({meta,page}:{meta:Meta;page:'overview'|'insights'}){
 const [filters,setFilters]=useState<Filters>(fresh('kaggle'));
 const [data,setData]=useState<{summary:Summary;charts:Charts}|null>(null),[error,setError]=useState('');
 useEffect(()=>{const ctrl=new AbortController();setData(null);setError('');
 Promise.all([api.summary(filters,ctrl.signal),api.charts(filters,ctrl.signal)]).then(([summary,charts])=>setData({summary,charts})).catch(e=>{if(!ctrl.signal.aborted)setError(msg(e))});return()=>ctrl.abort()},[filters]);
 return <><div className="page-heading"><div><h1>{page==='overview'?'Agricultural data overview':'EDA & insights'}</h1><p>{page==='overview'?'Explore historical farmer-query data through live Pandas summaries.':'Compare distributions and patterns; change filters to investigate the dataset.'}</p></div></div>
 <FiltersBar meta={meta} filters={filters} setFilters={setFilters}/><DatasetNote source={filters.source}/>
 {error?<ErrorBox message={error}/>:!data?<Loading/>:<>
 <div className="kpi-grid"><Kpi label="Matching queries" value={int(data.summary.total_queries)}/><Kpi label="Crops represented" value={data.summary.crop_count}/><Kpi label="Avg. question words" value={data.summary.avg_question_words}/><Kpi label={filters.source==='labelled'?'Query categories':'Avg. answer words'} value={filters.source==='labelled'?data.summary.type_count:data.summary.avg_answer_words}/></div>
 {page==='overview'&&<section className="insight-banner"><Database size={24}/><div><strong>{filters.source==='kaggle'?'Kaggle source data':'Labeled training dataset'}</strong><p>{filters.source==='kaggle'?int(meta.kaggle.raw_rows)+' original rows → '+int(meta.kaggle.clean_rows)+' cleaned records with one supported crop.':int(meta.data_rows)+' cleaned labeled questions. Most frequent matching category: '+(data.summary.top_type||'none')+'.'} Counts describe records, not disease prevalence.</p></div></section>}
 <div className="chart-grid">
 <Graph title="Queries by crop" data={data.charts.crop}/>
 {filters.source==='labelled'&&<Graph title="Query categories" data={data.charts.type} horizontal/>}
 <Graph title="Question length distribution" data={data.charts.question_length} note="Number of words, grouped into bins."/>
 <Graph title="Answer length distribution" data={data.charts.answer_length} note="Original answer word counts only."/>
 <Graph title="Mean text length by crop" data={data.charts.avg_lengths} compare/>
 {page==='insights'&&filters.source==='labelled'&&<><Graph title="Top states (India)" data={data.charts.state} horizontal/><Graph title="Frequent question words" data={data.charts.words} horizontal/></>}
 {page==='insights'&&<Graph title="Data cleaning stages" data={data.charts.cleaning} horizontal note="Full dataset pipeline; independent of filters."/>}
 </div>
 {page==='insights'&&filters.source==='labelled'&&<Heatmap charts={data.charts}/>}
 {page==='insights'&&<section className="data-card"><h3>Interpretation</h3><p>These graphs characterize historical questions and text length, not the prevalence of crop disease. The most frequently named crop in the selected records is <strong>{data.charts.crop[0]?.name||'not available'}</strong>. The sample is geographically and linguistically limited, and categories are available only for the labeled dataset. The project includes a reproducible Python EDA notebook with ten visuals.</p></section>}
 </>}
 </>
}
function Explore({meta}:{meta:Meta}){
 const [filters,setFilters]=useState<Filters>(fresh('labelled')),[term,setTerm]=useState(''),[search,setSearch]=useState(''),[sort,setSort]=useState('id'),[page,setPage]=useState(1);
 const [data,setData]=useState<QueryResult|null>(null),[error,setError]=useState('');
 useEffect(()=>{const ctrl=new AbortController();setData(null);setError('');api.queries(filters,search,sort,page,15,ctrl.signal).then(setData).catch(e=>{if(!ctrl.signal.aborted)setError(msg(e))});return()=>ctrl.abort()},[filters,search,sort,page]);
 function change(f:Filters){setFilters(f);setPage(1);setSort('id');setTerm('');setSearch('')}
 return <><div className="page-heading"><div><h1>Explore data</h1><p>Search, filter and sort individual cleaned records.</p></div></div><FiltersBar meta={meta} filters={filters} setFilters={change}/><DatasetNote source={filters.source}/>
 <div className="data-toolbar"><form className="search-form" onSubmit={e=>{e.preventDefault();setPage(1);setSearch(term)}}><label className="sr-only" htmlFor="search">Search records</label><Search size={17}/><input id="search" placeholder={filters.source==='kaggle'?'Search crop':'Search crop, question or category'} value={term} onChange={e=>setTerm(e.target.value)} maxLength={150}/><button className="primary-btn" type="submit">Search</button></form><label className="sort-field">Sort <select value={sort} onChange={e=>{setSort(e.target.value);setPage(1)}}><option value="id">Record ID ↑</option><option value="newest">Record ID ↓</option><option value="crop">Crop</option><option value="question_length">Question length</option><option value="answer_length">Answer length</option>{filters.source==='labelled'&&<><option value="type">Category</option><option value="state">State</option><option value="question">Question A–Z</option></>}</select></label></div>
 {error?<ErrorBox message={error}/>:!data?<Loading/>:<section className="data-card table-card"><div className="table-heading"><h3>Cleaned records</h3><span>{int(data.total)} matches</span></div><div className="table-wrap"><table><thead><tr><th>ID</th><th>Crop</th>{filters.source==='labelled'&&<><th>Question</th><th>Category</th><th>State (India)</th></>}<th>Question words</th><th>Answer words</th></tr></thead><tbody>{data.rows.map(r=><tr key={r.id}><td>{r.id}</td><td><span className={'crop-chip '+r.crop}>{r.crop}</span></td>{filters.source==='labelled'&&<><td className="question-cell">{r.question}</td><td>{r.query_type}</td><td>{r.state}</td></>}<td>{r.question_length}</td><td>{r.answer_length}</td></tr>)}</tbody></table></div>
 {!data.rows.length&&<div className="empty-state">No matching records. Try clearing a filter.</div>}
 <div className="pagination"><button aria-label="Previous page" className="secondary-btn" disabled={page<=1} onClick={()=>setPage(p=>p-1)}><ChevronLeft size={17}/>Previous</button><span>Page {page} of {Math.max(1,Math.ceil(data.total/15))}</span><button aria-label="Next page" className="secondary-btn" disabled={page*15>=data.total} onClick={()=>setPage(p=>p+1)}>Next<ChevronRight size={17}/></button></div></section>}
 </>
}
function Predictions({meta}:{meta:Meta}){
 const [crop,setCrop]=useState('wheat'),[description,setDescription]=useState(''),[result,setResult]=useState<Prediction|null>(null),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const m=meta.model;
 async function submit(e:React.FormEvent){e.preventDefault();setBusy(true);setError('');setResult(null);try{setResult(await api.predict({crop,description}))}catch(e){setError(msg(e))}finally{setBusy(false)}}
 return <><div className="page-heading"><div><h1>Query category prediction</h1><p>A single Logistic Regression model classifies the question, not the actual disease.</p></div></div>
 <div className="prediction-grid"><section className="data-card"><h3>Try the trained model</h3><form className="predict-form" onSubmit={submit}><label className="field">Crop<select aria-label="Crop" value={crop} onChange={e=>setCrop(e.target.value)}>{meta.crops.map(c=><option key={c} value={c}>{c}</option>)}</select></label><label className="field">Describe a farming problem<textarea aria-label="Describe a farming problem" required minLength={10} maxLength={500} rows={5} value={description} onChange={e=>setDescription(e.target.value)} placeholder="My wheat leaves have yellow stripes…"/></label><button className="primary-btn" disabled={busy||description.trim().length<10} type="submit">{busy?'Predicting…':'Predict category'} <ArrowRight size={17}/></button></form>{error&&<ErrorBox message={error}/>}</section>
 <section className="data-card result-card"><h3>Prediction result</h3>{result?<><div className="pred-label">{result.confidence>=result.threshold?result.label:'Uncertain category'}</div><p>{pct(result.confidence)} model probability for {result.label}. This is not a diagnosis or calibrated certainty.</p>{result.top3.map(p=><div className="prob-row" key={p.label}><div><span>{p.label}</span><strong>{pct(p.confidence)}</strong></div><div className="prob-track"><div style={{width:p.confidence*100+'%'}}/></div></div>)}</>:<div className="empty-state"><Brain size={25}/> Enter a question to see model output.</div>}</section></div>
 <div className="kpi-grid"><Kpi label="Test accuracy" value={pct(m.accuracy)}/><Kpi label="Majority baseline" value={pct(m.baseline_accuracy)}/><Kpi label="Macro F1" value={m.macro_f1.toFixed(3)}/><Kpi label="Test records" value={int(m.split_sizes.test)}/></div>
 <div className="prediction-grid"><Graph title="Accuracy comparison (%)" data={[{name:'Baseline',value:+(m.baseline_accuracy*100).toFixed(1)},{name:'Logistic regression',value:+(m.accuracy*100).toFixed(1)}]}/><section className="data-card"><h3>Model methodology</h3><p>TF-IDF converts crop and question text into numerical features. Logistic Regression predicts one of six existing labels. The majority-class model is the baseline.</p><ul><li>Training: {int(m.split_sizes.train)}</li><li>Validation: {int(m.split_sizes.validation)}</li><li>Testing: {int(m.split_sizes.test)}</li></ul><p>{m.note}</p></section></div>
 <section className="data-card"><h3>Per-class evaluation</h3><div className="table-wrap"><table><thead><tr><th>Category</th><th>Precision</th><th>Recall</th><th>F1-score</th><th>Test support</th></tr></thead><tbody>{m.labels.map(l=>{const r=m.classification_report[l];return <tr key={l}><td>{l}</td><td>{r.precision.toFixed(3)}</td><td>{r.recall.toFixed(3)}</td><td>{r['f1-score'].toFixed(3)}</td><td>{r.support}</td></tr>})}</tbody></table></div><p className="chart-note">Water Management has very few test examples; its score is less reliable than more frequent categories.</p></section>
 <section className="data-card"><h3>Confusion matrix</h3><p className="chart-note">Rows are actual labels; columns are predicted labels.</p><div className="table-wrap"><table className="heatmap"><thead><tr><th>Actual / predicted</th>{m.labels.map(l=><th key={l}>{l}</th>)}</tr></thead><tbody>{m.labels.map((l,i)=><tr key={l}><th>{l}</th>{m.confusion_matrix[i].map((n,j)=><td key={j} className={i===j?'diagonal':''}>{int(n)}</td>)}</tr>)}</tbody></table></div></section>
 </>
}
function About({meta}:{meta:Meta}){
 return <><div className="page-heading"><div><h1>About & methodology</h1><p>Introduction to Data Science semester project.</p></div></div><section className="data-card"><h3>Problem statement</h3><p>Help farmers describe crop problems in everyday language, retrieve curated guidance, and explore historical farmer queries through data science.</p></section>
 <div className="prediction-grid"><section className="data-card"><h3><Database size={20}/> Dataset sources</h3><p><a href={meta.kaggle.url} target="_blank" rel="noreferrer">{meta.kaggle.name}</a>: {int(meta.kaggle.raw_rows)} raw rows, {int(meta.kaggle.clean_rows)} cleaned derived rows. Original columns: {meta.kaggle.columns.join(', ')}.</p><p><a href="https://huggingface.co/datasets/AnmolNimmala0/KCC-cleaned-english-dataset" target="_blank" rel="noreferrer">KCC Cleaned English Dataset</a>: {int(meta.data_rows)} labeled records used for the historical classifier.</p><p>Local educational use. Confirm reuse rights and privacy requirements before public deployment.</p></section><section className="data-card"><h3><BookOpen size={20}/> Retrieval assistant</h3><p>{meta.rag.documents} curated source passages indexed with {meta.rag.embedding}. Curated passages are indexed as TF-IDF vectors; FAISS searches them when installed (with equivalent sparse cosine search as a fallback). Python formats retrieved summaries and reviewed actions with citations. No generative model, API key or database.</p></section></div>
 <section className="data-card"><h3>Simple technology flow</h3><p>The assistant combines crop-specific topic matching, word and character similarity, conversation context and reviewed crop-care guides. It presents actions first; technical retrieval scores remain in the API for evaluation, not in farmer chat.</p><div className="method-flow">{['CSV → Pandas & NumPy','Matplotlib & Seaborn EDA','TF-IDF + Logistic Regression','Curated knowledge + TF-IDF + FAISS','FastAPI → React + Recharts'].map(s=><div key={s}>{s}</div>)}</div></section>
 <section className="data-card"><h3>Limitations</h3><ul><li>Historical Indian data is not representative of Pakistani farming conditions.</li><li>Three supported crops; no live weather, market prices or chemical dosage prescriptions.</li><li>Query category is not a disease diagnosis. The chat gives practical first steps and may ask an optional follow-up.</li><li>Lexical retrieval is limited by the curated knowledge collection, even with spelling correction.</li></ul></section>
 <section className="data-card"><h3>Knowledge sources</h3><div className="source-directory">{Array.from(new Map(meta.documents.map(d=>[d.url,d])).values()).map(d=><a href={d.url} target="_blank" rel="noreferrer" key={d.url}><BookOpen size={15}/>{d.title}<ArrowRight size={14}/></a>)}</div></section></>
}
export default function DataPages({page}:{page:Exclude<Page,'chat'>}){
 const [meta,setMeta]=useState<Meta|null>(null),[error,setError]=useState('');
 useEffect(()=>{const ctrl=new AbortController();api.meta(ctrl.signal).then(setMeta).catch(e=>{if(!ctrl.signal.aborted)setError(msg(e))});return()=>ctrl.abort()},[]);
 if(error)return <div className="data-content"><ErrorBox message={error}/></div>;if(!meta)return <div className="data-content"><Loading/></div>;
 return <div className="data-content">{page==='overview'||page==='insights'?<Analytics key={page} meta={meta} page={page}/>:page==='explore'?<Explore meta={meta}/>:page==='predictions'?<Predictions meta={meta}/>:<About meta={meta}/>}</div>
}
