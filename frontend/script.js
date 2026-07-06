const identifyBtn=document.getElementById("identifyBtn");

const audioInput=document.getElementById("audioInput");

const loading=document.getElementById("loading");

const result=document.getElementById("result");

identifyBtn.addEventListener("click",async()=>{

    if(audioInput.files.length===0){

        alert("Please choose an audio file.");

        return;
    }

    loading.classList.remove("hidden");

    result.classList.add("hidden");

    const formData=new FormData();

    formData.append("file",audioInput.files[0]);

    const response=await fetch("https://sound-wave-match-engine-10-production.up.railway.app/identify",{

        method:"POST",

        body:formData

    });

    const data=await response.json();

    loading.classList.add("hidden");

    result.classList.remove("hidden");

    document.getElementById("songTitle").innerText=
        "Title : "+data.song.title;

    document.getElementById("artist").innerText=
        "Artist : "+data.song.aritist;

    document.getElementById("score").innerText=
        "Score : "+data.song.match_score;

});