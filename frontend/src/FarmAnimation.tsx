import {useEffect,useRef,useState} from 'react';
import movie from './assets/animation/farm-loop.mp4';
import still from './assets/animation/farm-poster.jpg';
import {Pause,Play} from 'lucide-react';

// The scene is rendered from real animated Blender meshes. Video avoids requiring
// a GPU-heavy 3D engine on a farmer's device. No network service is involved.
export function FarmAnimation(){
 const video=useRef<HTMLVideoElement>(null);
 const [playing,setPlaying]=useState(false);
 const [reduced,setReduced]=useState(()=>window.matchMedia('(prefers-reduced-motion: reduce)').matches);
 useEffect(()=>{const media=window.matchMedia('(prefers-reduced-motion: reduce)');const change=()=>setReduced(media.matches);media.addEventListener('change',change);return()=>media.removeEventListener('change',change)},[]);
 useEffect(()=>{const el=video.current;if(!el)return;if(reduced)el.pause();else el.play().catch(()=>{});},[reduced]);
 return <div className="farm-scene">
  <video ref={video} className="farm-video" src={movie} poster={still} muted playsInline loop preload="metadata" onPlay={()=>setPlaying(true)} onPause={()=>setPlaying(false)} aria-hidden="true" tabIndex={-1}/>
  <button className="farm-playback" type="button" aria-label={playing?'Pause farm animation':'Play farm animation'} title={playing?'Pause animation':'Play animation'} onClick={()=>{const el=video.current;if(el){if(el.paused)el.play().catch(()=>{});else el.pause()}}}>{playing?<Pause size={14}/>:<Play size={14}/>}</button>
 </div>;
}
