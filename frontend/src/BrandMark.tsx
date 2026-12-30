import mark from './assets/kisan-rahnuma-mark.png';

/** Reuse the same selected brand mark in the header, chat, and welcome. */
export function BrandMark({size=28,className=''}:{size?:number;className?:string}){
 return <img src={mark} alt="" aria-hidden="true" width={size} height={size} className={'brand-mark-img '+className} draggable={false}/>;
}

/** Two layered appearances of the source mark: mask the green leaf first,
 * then reveal the complete original asset. No loading gate or JavaScript timer. */
export function AnimatedBrandMark(){
 return <div className="animated-brand" aria-hidden="true">
  <img className="brand-lens" src={mark} alt="" draggable={false}/>
  <img className="brand-complete" src={mark} alt="" draggable={false}/>
 </div>;
}
