(function(){
var NL=document.documentElement.lang==="nl";
var cities=NL?[["Amsterdam",52.37,4.90],["Rotterdam",51.92,4.48],["Utrecht",52.09,5.12],["Eindhoven",51.44,5.47],["Groningen",53.22,6.57],["Maastricht",50.85,5.69]]:[["New York",40.71,-74.01],["Los Angeles",34.05,-118.24],["Chicago",41.88,-87.63],["Houston",29.76,-95.37],["Seattle",47.61,-122.33],["Denver",39.74,-104.99]];
var signs=NL?["Ram","Stier","Tweelingen","Kreeft","Leeuw","Maagd","Weegschaal","Schorpioen","Boogschutter","Steenbok","Waterman","Vissen"]:["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
var fortunes=window.NSI_FORTUNES||[];
var songs=window.NSI_SONGS||[];
var now=new Date();
var months=NL?["januari","februari","maart","april","mei","juni","juli","augustus","september","oktober","november","december"]:["January","February","March","April","May","June","July","August","September","October","November","December"];
var days=NL?["zondag","maandag","dinsdag","woensdag","donderdag","vrijdag","zaterdag"]:["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
var t=document.getElementById("today");
if(t)t.textContent=NL?days[now.getDay()]+" "+now.getDate()+" "+months[now.getMonth()]+" "+now.getFullYear():days[now.getDay()]+", "+months[now.getMonth()]+" "+now.getDate()+", "+now.getFullYear();
var issue=Math.floor((now-new Date(2026,11,14))/864e5)+1;
var ie=document.getElementById("issue");
if(ie)ie.textContent=(NL?"Jaargang I \u2014 Nr. ":"Vol. I \u2014 No. ")+issue;
var day=Math.floor((now-new Date(now.getFullYear(),0,0))/864e5);
function hash(n){var x=Math.sin(n)*43758.5453;return x-Math.floor(x);}
var seed=now.getFullYear()*10000+(now.getMonth()+1)*100+now.getDate();
var ranked=signs.map(function(s,i){return {sign:s,score:hash(seed*31+i*101)};})
  .sort(function(a,b){return b.score-a.score;}).slice(0,3);
var aside=document.createElement("aside");
aside.className="side";
var h='<div class="sidebox"><h3>'+(NL?"Weer in Nederland":"U.S. Weather")+'</h3><div id="wx">'+(NL?"Laden...":"Loading...")+'</div></div>';
h+='<div class="sidebox"><h3>'+(NL?"Horoscoop van vandaag":"Today\'s Horoscope")+'</h3>';
for(var i=0;i<ranked.length;i++){
  var f=fortunes.length?fortunes[Math.floor(hash(seed*17+i*57)*fortunes.length)]:"";
  h+='<p><b>'+(i+1)+'. '+ranked[i].sign+'.</b> '+f+'</p>';
}
h+='</div>';
if(songs.length){
  var s=songs[day%songs.length];
  h+='<div class="sidebox"><h3>'+(NL?"Volkslied van de dag":"American Folk Song of the Day")+'</h3><p><b>'+s[0]+'</b><br><i>'+s[1]+'</i></p><p class="lyrics">'+s[2].replace(/\n/g,"<br>")+'</p></div>';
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
var url="https://api.open-meteo.com/v1/forecast?latitude="+cities.map(function(c){return c[1]}).join(",")+"&longitude="+cities.map(function(c){return c[2]}).join(",")+"&current=temperature_2m,weather_code"+(NL?"":"&temperature_unit=fahrenheit")+"";
fetch(url).then(function(r){return r.json()}).then(function(d){
  var codes=NL?{0:"Helder",1:"Overwegend helder",2:"Half bewolkt",3:"Bewolkt",45:"Mist",48:"Mist",51:"Motregen",53:"Motregen",55:"Motregen",61:"Regen",63:"Regen",65:"Zware regen",71:"Sneeuw",73:"Sneeuw",75:"Zware sneeuw",80:"Buien",81:"Buien",82:"Buien",95:"Onweer"}:{0:"Clear",1:"Mainly clear",2:"Partly cloudy",3:"Overcast",45:"Fog",48:"Fog",51:"Drizzle",53:"Drizzle",55:"Drizzle",61:"Rain",63:"Rain",65:"Heavy rain",71:"Snow",73:"Snow",75:"Heavy snow",80:"Showers",81:"Showers",82:"Showers",95:"Thunderstorm"};
  var out="<table>";
  for(var i=0;i<cities.length;i++){
    var c=d[i].current;
    out+="<tr><td>"+cities[i][0]+"</td><td>"+Math.round(c.temperature_2m)+"&deg;"+(NL?"C":"F")+"</td><td>"+(codes[c.weather_code]||"")+"</td></tr>";
  }
  document.getElementById("wx").innerHTML=out+"</table>";
}).catch(function(){document.getElementById("wx").textContent=NL?"Weer niet beschikbaar.":"Weather unavailable.";});
})();
