import random
from flask import Flask, render_template, request, redirect, flash, url_for
from pymongo import MongoClient
from datetime import datetime
from bson.objectid import ObjectId
import os

app = Flask('Jumbled Words')
app.secret_key = os.environ.get('SECRETKEY')
cluster = MongoClient(os.environ.get('MONGOSTRING'))
db = cluster.jumbledwords
words_collection = db.words


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/add-word', methods=['POST'])
def add_word():
    word = request.form['word'].lower()
    if word:
        wordlist = list(word)
        random.shuffle(wordlist)
        shuffledword = ''.join(wordlist)
        words_collection.insert_one({"correctWord": word, "jumbledword" : shuffledword, "created_at": datetime.utcnow()})
        flash(f"Word '{word}' added successfully!")
    else:
        flash("No word entered!")
    return redirect('/')


@app.route('/play', methods=['GET', 'POST'])
def play():
    if request.method == 'GET':
        #allwords = list(words_collection.find())
        allwords = list(words_collection.aggregate([{"$sample":{"size":5}}]))
        return render_template('play_game.html', allwords=allwords)
    
    if request.method == "POST":
        useranswers = request.form.getlist('finalAnswer')
        correctanswers = request.form.getlist('correct_answer')
        correct = 0
        total = len(useranswers)

        for i in range(total):
            if useranswers[i].strip().lower() == correctanswers[i].strip().lower():
                correct += 1

        return render_template('result.html',score=correct,useranswers=useranswers,correctanswers=correctanswers)


if __name__ == '__main__':
    app.run(debug=True)
