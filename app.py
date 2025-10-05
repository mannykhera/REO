
from flask import Flask, render_template, request, send_file
import os #operating system module from Python
import spacy #nlp for stopwords to easily filter keywords
import re #regular expression library. to clean text

nlp = spacy.load("en_core_web_sm")
stopwords = nlp.Defaults.stop_words

    # \s+ means “one or more spaces
    # r is RAW, as in writing on a chalkboard before teacher interprets
    # re.sub finds and replaces text according to rules ahead.
    # Line 1 = clean content (remove unwanted characters)
    # Line 2 = tidy spaces (make it readable and consistent)
def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text) #keep only letters, numbers, spaces
    text = re.sub(r"\s+", " ", text).strip()
    return text 

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads" #sends uploads to secure folder

@app.route("/") #links a template to front-end homepage "home"
def home():
    return render_template("index.html") #links to HTML front-end we made

#/upload is a mailbox, methods=POST is a rule saying:mailbox only accepts incoming letters (data), not normal visits.
# HTML form (input box) is a package drop-off station. 
# User comes in, drops off 2 pacakages: 1=resume, 1=jobad.
# request.files is mailroom desk/holds all the files.
# reguest.files.GET(resume) goes to mailroom and says "can I get the package called resume?
# request.files.GET(jobad) same as above, but for package labeled jobad.

@app.route("/upload", methods =["POST"]) 
def upload_files():

    #.form gives the user a form to fill, .files gives them an upload to complete.
    jobad_text = request.form.get("jobad_text")
    resume = request.files.get("resume")

    if not resume or not jobad_text: # if variables are not included, not permitted to continue.
        return "Missing job ad or resume text."
           
    #os.path.join combines folder (contents) and filename
    resume_path = os.path.join(app.config["UPLOAD_FOLDER"], resume.filename)

    # resumes/ads will be saved to uploads folder
    # below takes the package labeled "resume" from the mailroom DESK, put it on a shelf at this EXACT spot in the storage room.
    resume.save(resume_path)

     # open the ad in read mode, and nickname it "f"
    # "with" temporarily and safely pulls the file, and auto-returns it when we are done.
    with open(resume_path, "r", encoding="utf-8", errors="replace") as f:
        resume_text = f.read()


    #using the previously defined clean_text function to specify characters.
    resume_clean = clean_text(resume_text)
    jobad_clean = clean_text(jobad_text)
                             
    #cleaning the text, splitting them into individual words, new variable.
    resume_words = resume_clean.split()
    jobad_words = jobad_clean.split()

    # job ad pile = shopping list
    # resume pile = whats already in the fridge 
    # subtraction is what's LEFT to buy 
    # missing words is the final shopping list
    # ALL UNIQUE WORDS, NO DUPLICATES 
    missing_words = set(jobad_words) - set(resume_words)

    # defined list of words we want to ignore with spaCy imported
    filtered_words = [word for word in missing_words if word.lower() not in stopwords]

    # slightly confusing line. The void quotes with a comma are meant to join the strings with a comma when printed. 
    # without the comma, it would look like teamsuccessleadership, instead of with commas.
    # .join will combine the strings when printed.
    optimized_resume = resume_text + "\n\n---\nOptimized Keywords: \n" + ", ".join(filtered_words)


    # lines below will: create new (optimized)file, re-name, saving as new file.
    #this is the same as line 33/34, except adds optimized pre-fix to filename for context
    optimized_path = os.path.join(app.config["UPLOAD_FOLDER"], "optimized_" + resume.filename)

    # opening the optimized path in write mode, converting to new v. optimized resume
    with open(optimized_path, "w", encoding="utf-8") as f:
        f.write(optimized_resume)

      # final step of shopping. checked the list, filtered the junk, now we hand the clean list of words back to the user so they know what to get.
    # the formula below = render_template(template_name, variable_name=value) into TEMPLATE file.
    return render_template("results.html", keywords=filtered_words, download_filename="optimized_" + resume.filename)

    #new web route. flask will run the function download_file.
    #<filename> = dynamic variable.

@app.route("/download/<filename>")
def download_file(filename):
    path = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    #this returns the file back to user as a downloadable attachm.
    return send_file(path, as_attachment=True)


# CHECKPOINT: at this point, we can now upload & paste, process, and display the output. 
    

if __name__ == "__main__":
    app.run(debug=True) #creates ability to debug