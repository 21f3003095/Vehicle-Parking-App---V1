from flask import Flask, render_template
# , request, redirect, url_for, flash
# from flask_sqlalchemy import sqlalchemy 

app = Flask(__name__)
# db = sqlalchemy(app)

import config
import models
import api
import routes


if __name__== '__main__':
    app.run(debug=True)