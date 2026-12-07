// shared helpers: deterministic animation by time t (seconds)
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const prog=(t,s,d)=>clamp((t-s)/d);
const eo=k=>1-Math.pow(1-k,3);               // ease out cubic
const eio=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
const back=k=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(k-1,3)+c1*Math.pow(k-1,2);}; // overshoot
const $=id=>document.getElementById(id);
function show(el,a,y=0,s=1,extra=''){el.style.opacity=a;el.style.transform=`translateY(${y}px) scale(${s}) ${extra}`;}
function seg(t,s,e){return t>=s&&t<e;}
