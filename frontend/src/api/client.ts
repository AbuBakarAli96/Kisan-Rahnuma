export type Filters={source:'labelled'|'kaggle';crop:string;type:string;state:string};
export type Point={name:string;value:number;answer?:number};
export type Similarity={score:number;normalized_score:number;eligible:boolean;word_score:number;character_score:number;topic_bonus:number;matched_topics:string[];retrieval_query:string};
export type Source={id?:string;title:string;publisher?:string;url:string;problem?:string;text:string} & Partial<Similarity>;
export type Prediction={label:string;confidence:number;threshold:number;top3:{label:string;confidence:number}[]};
export type Model={accuracy:number;macro_f1:number;baseline_accuracy:number;baseline_macro_f1:number;min_confidence:number;split_sizes:Record<string,number>;labels:string[];classification_report:Record<string,{precision:number;recall:number;'f1-score':number;support:number}>;confusion_matrix:number[][];note:string};
export type Options={crops:string[];types:string[];states:string[]};
export type Health={status:string;model_loaded:boolean;index_loaded:boolean;csv_loaded:boolean;data_rows:number;kaggle_rows:number};
export type Meta=Options & {data_rows:number;kaggle_rows:number;kaggle_options:Options;model:Model;rag:{embedding:string;official:number;documents:number;splitter:string;mode:string;chat_lexical_floor:number;chat_selection:string;hybrid_max_score:number};kaggle:{name:string;url:string;raw_rows:number;clean_rows:number;columns:string[];missing:Record<string,number>;note:string};documents:Source[]};
export type Summary={total_queries:number;crop_count:number;type_count:number;state_count:number;top_type:string|null;avg_question_words:number;avg_answer_words:number};
export type Charts={crop:Point[];type:Point[];state:Point[];question_length:Point[];answer_length:Point[];words:Point[];avg_lengths:Point[];heatmap:{crop:string;type:string;value:number}[];cleaning:Point[]};
export type QueryRow={id:number;crop:string;query_type:string;question:string;state:string;question_length:number;answer_length:number;source:string};
export type QueryResult={rows:QueryRow[];total:number;page:number;page_size:number};
export type ChatResponse={status:'answered'|'needs_crop'|'needs_detail'|'no_evidence';crop:'wheat'|'rice'|'cotton'|null;message:string;issue:string|null;prediction:Prediction|null;steps:{text:string;source_id:string}[];sources:Source[];follow_up:string|null;choices:string[];context_query:string|null;generation_mode:string;response_kind:'guidance'|'triage'|'calculation';normalized_query?:string;retrieval?:{status:'matched'|'rejected'|'not_run'|'no_candidates';policy?:string;reason?:'below_threshold'|'evidence_rules';candidate?:Similarity & {id:string;title:string;problem:string}}};
const base=(import.meta.env.VITE_API_URL||'/api/v1').replace(/\/$/,'');
function query(values:Record<string,string|number>){
 const p=new URLSearchParams();Object.entries(values).forEach(([k,v])=>{if(v!=='')p.set(k,String(v))});return p.size?'?'+p.toString():'';
}
async function request<T>(path:string,signal?:AbortSignal,body?:unknown):Promise<T>{
 const ctrl=new AbortController(),timeout=setTimeout(()=>ctrl.abort(),20000);
 const abort=()=>ctrl.abort();if(signal?.aborted)ctrl.abort();else signal?.addEventListener('abort',abort,{once:true});
 try{
  const r=await fetch(base+path,{signal:ctrl.signal,method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined});
  const payload=await r.json();if(!r.ok||!payload.success)throw new Error(payload.error?.message||'Request failed.');return payload.data as T;
 }catch(e){
  if(signal?.aborted)throw new DOMException('Cancelled','AbortError');
  if(e instanceof TypeError)throw new Error('Cannot connect to the backend. Start the API at port 8000 and try again.');
  if(e instanceof DOMException&&e.name==='AbortError')throw new Error('The request timed out. Please try again.');throw e;
 }finally{clearTimeout(timeout);signal?.removeEventListener('abort',abort)}
}
export const api={
 health:(s?:AbortSignal)=>request<Health>('/health',s),
 meta:(s?:AbortSignal)=>request<Meta>('/meta/options',s),
 summary:(f:Filters,s?:AbortSignal)=>request<Summary>('/stats/summary'+query(f),s),
 charts:(f:Filters,s?:AbortSignal)=>request<Charts>('/stats/charts'+query(f),s),
 queries:(f:Filters,search:string,sort:string,page:number,pageSize:number,s?:AbortSignal)=>request<QueryResult>('/queries'+query({...f,search,sort,page,page_size:pageSize}),s),
 predict:(b:{crop:string;description:string})=>request<Prediction>('/predict',undefined,b)
};
export const chatApi=(b:{query:string;crop_context:string|null;previous_question:string|null;greeting_period?:'morning'|'afternoon'|'evening'|'night'},s?:AbortSignal)=>request<ChatResponse>('/chat',s,b);
