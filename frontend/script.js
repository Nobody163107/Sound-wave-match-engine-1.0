const identifyBtn = document.getElementById("identifyBtn");
const recordBtn = document.getElementById("recordBtn");

const audioInput = document.getElementById("audioInput");

const loading = document.getElementById("loading");
const result = document.getElementById("result");

const songTitle = document.getElementById("songTitle");
const artist = document.getElementById("artist");
const score = document.getElementById("score");

const API =
"https://sound-wave-match-engine-10-production.up.railway.app/identify";
// const API =
// "http://127.0.0.1:8000/identify";


// ======================================================
// Upload existing file
// ======================================================

identifyBtn.addEventListener("click", async () => {

    if(audioInput.files.length===0){

        alert("Choose an audio file.");

        return;

    }

    await identify(audioInput.files[0]);

});


// ======================================================
// Microphone Recording
// ======================================================

let recorder;

let chunks=[];

let recording=false;

let stream;

recordBtn.addEventListener("click",async()=>{

    if(!recording){

        stream = await navigator.mediaDevices.getUserMedia({
            audio:true
        });

        recorder = new MediaRecorder(stream);

        chunks=[];

        recorder.ondataavailable=(e)=>{

            chunks.push(e.data);

        };

        recorder.onstop = async ()=>{

            const blob = new Blob(chunks,{
                type:"audio/webm"
            });

            const file = new File(
                [blob],
                "recording.webm",
                {
                    type:blob.type
                }
            );

            await identify(file);

            stream.getTracks().forEach(track=>track.stop());

        };

        recorder.start();

        recording=true;

        recordBtn.innerText="⏹ Stop Recording";

    }

    else{

        recorder.stop();

        recording=false;

        recordBtn.innerText="🎤 Record Audio";

    }

});


// ======================================================
// Common Identification Function
// ======================================================

async function identify(file){

    loading.classList.remove("hidden");

    result.classList.add("hidden");

    identifyBtn.disabled=true;

    recordBtn.disabled=true;

    const formData = new FormData();

    formData.append("file",file);

    try{
        console.log("Uploading..")
        const response = await fetch(API,{

            method:"POST",

            body:formData

        });
        console.log(response.status)
        const data = await response.json();
        console.log(data);
        if(data.status!=="success"){

            alert("No match found.");

            return;

        }

        songTitle.innerText =
            data.song.title;

        artist.innerText =
            "👤 "+data.song.artist;

        score.innerText =
            "⭐ Match Score : "+data.song.match_score;

        result.classList.remove("hidden");

    }

    catch(err){

        console.error(err);

        alert("Something went wrong.");

    }

    finally{

        loading.classList.add("hidden");

        identifyBtn.disabled=false;

        recordBtn.disabled=false;

    }

}