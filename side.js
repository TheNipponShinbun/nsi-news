(function(){
var cities=[["New York",40.71,-74.01],["Los Angeles",34.05,-118.24],["Chicago",41.88,-87.63],["Houston",29.76,-95.37],["Seattle",47.61,-122.33],["Denver",39.74,-104.99]];
var signs=["Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra","Scorpio","Sagittarius","Capricorn","Aquarius","Pisces"];
var fortunes=[
"A letter you have been waiting for is closer than you think.",
"Begin the small task first; the large one will follow.",
"A stranger's remark today contains a useful hint.",
"Keep your plans simple and your word exact.",
"An old song will remind you of the right decision.",
"Money saved quietly today works twice tomorrow.",
"Say less, listen more, and the room will agree with you.",
"A short walk changes the answer to a long question.",
"Finish one thing completely before starting another.",
"Good news travels slowly, but it is traveling.",
"Trust the first number you wrote down.",
"An unexpected guest brings an expected joy."];
var songs=[
["Oh! Susanna","Stephen Foster, 1848","I came from Alabama with my banjo on my knee,\nI'm going to Louisiana, my true love for to see."],
["Yankee Doodle","Traditional, 18th century","Yankee Doodle went to town\na-riding on a pony;\nhe stuck a feather in his cap\nand called it macaroni."],
["Home on the Range","Brewster Higley, 1872","Oh, give me a home where the buffalo roam,\nwhere the deer and the antelope play."],
["Shenandoah","Traditional","Oh Shenandoah, I long to hear you,\naway, you rolling river."],
["Amazing Grace","John Newton, 1779","Amazing grace! How sweet the sound\nthat saved a wretch like me."],
["Oh My Darling, Clementine","Percy Montrose, 1884","In a cavern, in a canyon,\nexcavating for a mine,\nlived a miner, forty-niner,\nand his daughter Clementine."],
["Red River Valley","Traditional","From this valley they say you are going,\nwe will miss your bright eyes and sweet smile."],
["When the Saints Go Marching In","Traditional","Oh, when the saints go marching in,\noh, when the saints go marching in,\noh Lord, I want to be in that number."],
["Turkey in the Straw","Traditional","As I was going down the road\nwith a tired team and a heavy load,\nI cracked my whip and the leader sprung,\nI says day-day to the wagon tongue."],
["Camptown Races","Stephen Foster, 1850","The Camptown ladies sing this song,\ndoo-dah! doo-dah!\nThe Camptown racetrack's five miles long,\noh, doo-dah day!"],
["Aura Lee","George Poulton, 1861","As the blackbird in the spring\n'neath the willow tree,\nsat and piped, I heard him sing,\nsinging Aura Lee."],
["The Yellow Rose of Texas","Traditional, 1858","There's a yellow rose in Texas\nthat I am going to see,\nno other fellow knows her,\nno, not half as well as me."],
["My Old Kentucky Home","Stephen Foster, 1853","The sun shines bright in the old Kentucky home,\n'tis summer, the people are gay."],
["Battle Hymn of the Republic","Julia Ward Howe, 1862","Mine eyes have seen the glory\nof the coming of the Lord;\nhe is trampling out the vintage\nwhere the grapes of wrath are stored."]];
var now=new Date();
var months=["January","February","March","April","May","June","July","August","September","October","November","December"];
var days=["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
var t=document.getElementById("today");
if(t)t.textContent=days[now.getDay()]+", "+months[now.getMonth()]+" "+now.getDate()+", "+now.getFullYear();
var issue=Math.floor((now-new Date(2026,11,14))/864e5)+1;
var ie=document.getElementById("issue");
if(ie)ie.textContent="Vol. I \u2014 No. "+issue;
var day=Math.floor((now-new Date(now.getFullYear(),0,0))/864e5);
var aside=document.createElement("aside");
aside.className="side";
var h='<div class="sidebox"><h3>U.S. Weather</h3><div id="wx">Loading...</div></div>';
h+='<div class="sidebox"><h3>Today\'s Horoscope</h3>';
for(var i=0;i<signs.length;i++){
  h+='<p><b>'+signs[i]+'.</b> '+fortunes[(day+i)%fortunes.length]+'</p>';
}
h+='</div>';
var s=songs[day%songs.length];
h+='<div class="sidebox"><h3>American Folk Song of the Day</h3><p><b>'+s[0]+'</b><br><i>'+s[1]+'</i></p><p class="lyrics">'+s[2].replace(/\n/g,"<br>")+'</p></div>';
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
