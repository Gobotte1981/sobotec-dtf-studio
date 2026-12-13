// PhotoCraft Color to Alpha — JavaScript port of opacity/remap/unmix from crates/algo/src/color_to_alpha.rs.
// Copyright (c) 2026 ArtCraft Team and the PhotoCraft contributors; MIT. See photocraft-license.txt.
// Upstream blob 53e86f04f6d6886e6968ba4414b5cb3811d7c183; port restricted to encoded 8-bit RGB + alpha.
const clamp=x=>Math.max(0,Math.min(1,x));
export function opacity(colour,key){let a=0;for(let i=0;i<colour.length;i++){const p=colour[i],c=key[i];const ai=p>c?(c<1?(p-c)/(1-c):1):p<c?(c>0?(c-p)/c:1):0;if(Number.isFinite(ai))a=Math.max(a,ai);}return clamp(a);}
export function remap(a,t,o){return a<=t?0:a>=o?1:clamp((a-t)/(o-t));}
export function unmix(colour,key,t,o){const a=remap(opacity(colour,key),t,o);if(a>=1)return 1;for(let i=0;i<colour.length;i++)colour[i]=a<=0?key[i]:clamp(key[i]+(colour[i]-key[i])/a);return Math.max(0,a);}
export async function applyColorToAlpha(image,key,t,o,valid=()=>true){const d=image.data,c=[0,0,0];let changed=0;for(let i=0;i<d.length;i+=4){if(d[i+3]){for(let k=0;k<3;k++)c[k]=d[i+k]/255;const a=unmix(c,key,t,o);if(a<1){for(let k=0;k<3;k++)d[i+k]=Math.round(c[k]*255);d[i+3]=Math.round(d[i+3]*a);changed++;}}if(i&&i%1000000===0){await new Promise(r=>setTimeout(r,0));if(!valid())return null;}}return {im:image,changed};}
