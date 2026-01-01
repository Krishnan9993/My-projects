const btn = document.getElementById("move-random");

btn.addEventListener("mouseover", ()=>{
  btn.style.position="absolute";
  btn.style.top=Math.random()*80+"%";
  btn.style.left=Math.random()*80+"%";
});
