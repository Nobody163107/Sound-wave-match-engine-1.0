import os
import shutil
from pydub import AudioSegment
from fastapi import FastAPI
from fastapi import UploadFile, File, HTTPException
from src.search import identify_song
from fastapi.middleware.cors import CORSMiddleware
from src.database import get_db_conn
app = FastAPI(title="SoundWave Matching Engine", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def message(): 
    return {"Status": "Running", 
            "Message": "Welcome to SoundWave Matching Engine"}


@app.post("/identify")
async def identify_audio(file: UploadFile = File(...)): 
    """
    Takes a live recording or audio file blob,
    processes through the DSP pipeline and returns the top result
    """
    # extensions allowed
    ext = [
    ".mp3",
    ".wav",
    ".webm"
]
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in ext and file.filename != "blob":
        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format."
        )
    
    temp_dir = "data/temp"
    os.makedirs(temp_dir, exist_ok=True)
    
    temp_file = os.path.join(temp_dir, file.filename)
    wav_file = temp_file
    
    try: 
            

        with open(temp_file, "wb") as buffer: 
            shutil.copyfileobj(file.file, buffer)
        if file_ext == ".webm":

            wav_file = temp_file.replace(".webm", ".wav")

            AudioSegment.from_file(temp_file).export(
                wav_file,
                format="wav"
            )
            print("----------------")
            print("Input :", temp_file)
            print("Converted :", wav_file)
            print("Exists :", os.path.exists(wav_file))
            print("----------------")
        result = identify_song(wav_file)
        if not result: 
            return {
                "status": "404 not foound", 
                "Detail" : "Such a song doesnt exist"
            }
        song_id, score = result
        conn = get_db_conn()
        cursor = conn.cursor()

        cursor.execute("SELECT title, artist FROM songs WHERE id = ?", (song_id, ))
        row = cursor.fetchone()

        if not row: 
            raise HTTPException(status_code=500, detail="Found the match but no registry metadata found.")
        title, artist = row
        conn.close()


        return {
            "status": "success",
            "song": {
                "id": song_id, 
                "title": title,
                "artist": artist,
                "match_score": score
                
            } 
}   
    except Exception as e:
        print(f"Error occured : {e}")
        

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    finally: 
        for f in [temp_file, wav_file]:

             if os.path.exists(f):

                    os.remove(f)
@app.post("/health")
async def health_check():
    """Simple ping check to make sure the app is running. """
    return {"status": "Engine running", "health": "Healthy"}
            