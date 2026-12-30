import type {ChatResponse} from './api/client';

export type Message={id:number;role:'user'|'assistant';text:string;response?:ChatResponse;error?:boolean};
export type SavedConversation={
 id:string;title:string;createdAt:number;updatedAt:number;messages:Message[];
 crop:string|null;previous:string|null;
};
export type HistoryState={version:1;activeId:string|null;conversations:SavedConversation[]};
export const HISTORY_KEY='kisan-rahnuma.conversations.v1';
const empty=():HistoryState=>({version:1,activeId:null,conversations:[]});
export function newId(){return typeof crypto.randomUUID==='function'?crypto.randomUUID():Date.now().toString(36)+'-'+Math.random().toString(36).slice(2)}
function textOrNull(x:unknown):x is string|null{return x===null||typeof x==='string'}
function object(x:unknown):x is Record<string,unknown>{return !!x&&typeof x==='object'&&!Array.isArray(x)}
function messageValid(x:unknown):x is Message{
 if(!object(x)||!Number.isFinite(x.id)||!['assistant','user'].includes(String(x.role))||typeof x.text!=='string')return false;
 if(x.response===undefined)return true;
 const r=x.response;
 return object(r)&&typeof r.message==='string'&&textOrNull(r.crop)&&textOrNull(r.context_query)
  &&textOrNull(r.issue)&&textOrNull(r.follow_up)&&Array.isArray(r.steps)&&r.steps.every(s=>object(s)&&typeof s.text==='string'&&typeof s.source_id==='string')
  &&Array.isArray(r.sources)&&r.sources.every(s=>object(s)&&typeof s.title==='string'&&typeof s.url==='string'&&typeof s.text==='string')
  &&Array.isArray(r.choices)&&r.choices.every(c=>typeof c==='string');
}
function conversationValid(x:unknown):x is SavedConversation{
 return object(x)&&typeof x.id==='string'&&typeof x.title==='string'&&typeof x.createdAt==='number'&&Number.isFinite(x.createdAt)&&typeof x.updatedAt==='number'&&Number.isFinite(x.updatedAt)
 &&textOrNull(x.crop)&&textOrNull(x.previous)&&Array.isArray(x.messages)&&x.messages.length>0&&x.messages.every(messageValid);
}
export function readHistory():{state:HistoryState;warning:string|null}{
 try{
  const raw=localStorage.getItem(HISTORY_KEY);if(!raw)return {state:empty(),warning:null};
  const data:unknown=JSON.parse(raw);
  if(!object(data)||data.version!==1||!Array.isArray(data.conversations))throw new Error('Invalid history');
  const conversations=data.conversations.filter(conversationValid).sort((a,b)=>b.updatedAt-a.updatedAt);
  const activeId=typeof data.activeId==='string'&&conversations.some(c=>c.id===data.activeId)?data.activeId:null;
  return {state:{version:1,activeId,conversations},warning:conversations.length!==data.conversations.length?'Some saved chats could not be read.':null};
 }catch{return {state:empty(),warning:'Browser history could not be read. Chats can still be used in this tab.'}}
}
export function writeHistory(state:HistoryState):string|null{
 try{localStorage.setItem(HISTORY_KEY,JSON.stringify(state));return null}
 catch{return 'Chat history could not be saved to this browser. Your current chats are available in this tab; free browser storage or allow site storage before closing.'}
}
export function conversationTitle(messages:Message[],crop:string|null){
 const questions=messages.filter(m=>m.role==='user').map(m=>m.text.trim());
 const specific=questions.find(q=>! /^(hi|hello|hey|assalam[ -]?o?[ -]?alaikum|salam|wheat|rice|cotton)[!.\s]*$/i.test(q));
 const title=specific||(crop?crop[0].toUpperCase()+crop.slice(1)+' consultation':questions[0]||'New conversation');
 return title.length>55?title.slice(0,54).trimEnd()+'…':title;
}
export function updateConversation(state:HistoryState,conversation:SavedConversation,activate=true):HistoryState{
 const conversations=[conversation,...state.conversations.filter(c=>c.id!==conversation.id)].sort((a,b)=>b.updatedAt-a.updatedAt);
 return {version:1,activeId:activate?conversation.id:state.activeId,conversations};
}
export function removeConversation(state:HistoryState,id:string):HistoryState{
 return {...state,activeId:state.activeId===id?null:state.activeId,conversations:state.conversations.filter(c=>c.id!==id)};
}
export function formatHistoryDate(timestamp:number){
 return new Intl.DateTimeFormat(undefined,{month:'short',day:'numeric',...(new Date(timestamp).getFullYear()!==new Date().getFullYear()?{year:'numeric'}:{})}).format(timestamp);
}
