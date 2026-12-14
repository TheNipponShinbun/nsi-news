(function(){
var cities=[["New York",40.71,-74.01],["Los Angeles",34.05,-118.24],["Chicago",41.88,-87.63],["Houston",29.76,-95.37],["Seattle",47.61,-122.33],["Denver",39.74,-104.99]];
var signs=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
var fortunes=window.NSI_FORTUNES||[];
var songs=window.NSI_SONGS||[];
var now=new Date();
var months=["January","February","March","April","May","June","July","August","September","October","November","December"];
var days=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
var t=document.getElementById("today");
if(t)t.textContent=days[now.getDay()]+", "+months[now.getMonth()]+" "+now.getDate()+", "+now.getFullYear();
var issue=Math.floor((now-new Date(2026,11,14))/864e5)+1;
var ie=document.getElementById("issue");
if(ie)ie.textContent="Vol. I \u2014 No. "+issue;
var day=Math.floor((now-new Date(now.getFullYear(),0,0))/864e5);
function hash(n){var x=Math.sin(n)*43758.5453;return x-Math.floor(x);}
var seed=now.getFullYear()*10000+(now.getMonth()+1)*100+now.getDate();
var ranked=signs.map(function(s,i){return {sign:s,score:hash(seed*31+i*101)};})
  .sort(function(a,b){return b.score-a.score;}).slice(0,3);
var aside=document.createElement("aside");
aside.className="side";
var h='<div class="sidebox"><h3>U.S. Weather</h3><div id="wx">Loading...</div></div>';
h+='<div class="sidebox"><h3>Today\'s Horoscope</h3>';
for(var i=0;i<ranked.length;i++){
  var f=fortunes.length?fortunes[Math.floor(hash(seed*17+i*57)*fortunes.length)]:"";
  h+='<p><b>'+(i+1)+'. '+ranked[i].sign+'.</b> '+f+'</p>';
}
h+='</div>';
if(songs.length){
  var s=songs[day%songs.length];
  h+='<div class="sidebox"><h3>American Folk Song of the Day</h3><p><b>'+s[0]+'</b><br><i>'+s[1]+'</i></p><p class="lyrics">'+s[2].replace(/\n/g,"<br>")+'</p></div>';
}
aside.innerHTML=h;
var wrap=document.querySelector(".wrap");
var nav=wrap.querySelector("nav");
var footer=wrap.querySelector("footer");
var layout=document.createElement("div");layout.className="layout";
var main=document.createElement("main");
var node=nav.nextSibling;
while(node&&node!==footer){var next=node.nextSibling;main.appendChild(node);node=next;}
layout.appendChild(main);layout.appendChild(aside);
wrap.insertBefore(layout,footer);
var url="https://api.open-meteo.com/v1/forecast?latitude="+cities.map(function(c){return c[1]}).join(",")+"&longitude="+cities.map(function(c){return c[2]}).join(",")+"&current=temperature_2m,weather_code&temperature_unit=fahrenheit";
fetch(url).then(function(r){return r.json()}).then(function(d){
  var codes={0:"Clear",1:"Mainly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",48:"Fog",51:"Drizzle",53:"Drizzle",55:"Drizzle",61:"Rain",63:"Rain",65:"Heavy rain",71:"Snow",73:"Snow",75:"Heavy snow",80:"Showers",81:"Showers",82:"Showers",95:"Thunderstorm"};
  var out="<table>";
  for(var i=0;i<cities.length;i++){
    var c=d[i].current;
    out+="<tr><td>"+cities[i][0]+"</td><td>"+Math.round(c.temperature_2m)+"&deg;F</td><td>"+(codes[c.weather_code]||"")+"</td></tr>";
  }
  document.getElementById("wx").innerHTML=out+"</table>";
}).catch(function(){document.getElementById("wx").textContent="Weather unavailable.";});
})();
