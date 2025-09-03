#----------------------------------------------------------------------------#
# Imports
#----------------------------------------------------------------------------#

import json
import dateutil.parser
import babel
from flask import Flask, render_template, request, Response, flash, redirect, url_for
from flask_moment import Moment
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm.attributes import flag_modified
from flask_migrate import Migrate
import logging
from logging import Formatter, FileHandler
from flask_wtf import Form
from forms import *
from datetime import datetime, timezone
#----------------------------------------------------------------------------#
# App Config.
#----------------------------------------------------------------------------#

app = Flask(__name__)

app.config.from_object('config')

db = SQLAlchemy(app)
migrate = Migrate(app, db)
moment = Moment(app)

from models import *

# TODO Implement Show and Artist models, and complete all model relationships and properties, as a database migration.

#----------------------------------------------------------------------------#
# Filters.
#----------------------------------------------------------------------------#

def format_datetime(value, format='medium'):
  date = dateutil.parser.parse(value)
  if format == 'full':
      format="EEEE MMMM, d, y 'at' h:mma"
  elif format == 'medium':
      format="EE MM, dd, y h:mma"
  return babel.dates.format_datetime(date, format, locale='en')

app.jinja_env.filters['datetime'] = format_datetime

#----------------------------------------------------------------------------#
# Controllers.
#----------------------------------------------------------------------------#

@app.route('/')
def index():
  return render_template('pages/home.html')


#  Venues
#  ----------------------------------------------------------------

@app.route('/venues')
def venues():
  # TODO: replace with real venues data.
  #       num_upcoming_shows should be aggregated based on number of upcoming shows per venue.
  # CHECK
  cities_states = Venue.query.with_entities(Venue.city, Venue.state).group_by(Venue.city, Venue.state).all()

  data = []
  for city, state in cities_states:
    venues = (
        Venue.query
        .filter_by(city=city, state=state)
        .all()
    )
    venues_formatted = []
    for v in venues:
      venues_formatted.append({
          "id": v.id,
          "name": v.name,
          "num_upcoming_shows": v.upcoming_shows_count
      })
    data.append({
        "city": city,
        "state": state,
        "venues": venues_formatted
    })
  return render_template('pages/venues.html', areas=data)

@app.route('/venues/search', methods=['POST'])
def search_venues():
  # TODO: implement search on venues with partial string search. Ensure it is case-insensitive.
  # seach for Hop should return "The Musical Hop".
  # search for "Music" should return "The Musical Hop" and "Park Square Live Music & Coffee"
  # CHECK
  search_term = request.form.get('search_term', '')
  venues = Venue.query.filter(Venue.name.ilike(f"%{search_term}%")).all()
  data = []
  for venue in venues:
    data.append({
      "id": venue.id,
      "name": venue.name,
      "num_upcoming_shows": venue.upcoming_shows_count,
    })
  response = {
    "count": len(data),
    "data": data
  }
  return render_template('pages/search_venues.html', results=response, search_term=search_term)

@app.route('/venues/<int:venue_id>')
def show_venue(venue_id):
  # shows the venue page with the given venue_id
  # TODO: replace with real venue data from the venues table, using venue_id
  # CHECK
  data = Venue.query.get(venue_id)
  print(data.__dict__)
  return render_template('pages/show_venue.html', venue=data)

#  Create Venue
#  ----------------------------------------------------------------

@app.route('/venues/create', methods=['GET'])
def create_venue_form():
  form = VenueForm()
  return render_template('forms/new_venue.html', form=form)

@app.route('/venues/create', methods=['POST'])
def create_venue_submission():
  # TODO: insert form data as a new Venue record in the db, instead
  # TODO: modify data to be the data object returned from db insertion
  # CHECK
  try:
        genres_list = request.form.getlist('genres')
        venue = Venue(
          name=request.form['name'],
          city=request.form['city'],
          state=request.form['state'],
          phone=request.form['phone'],
          address=request.form['address'],
          genres=genres_list,
          facebook_link=request.form['facebook_link'],
          image_link=request.form['image_link'],
          website_link=request.form['website_link'],
          seeking_talent=request.form.get("seeking_talent") == "y",
          seeking_description=request.form['seeking_description'],
        )
        db.session.add(venue)
        db.session.commit()
        flash('Venue ' + request.form['name'] + ' was successfully listed!')
  except:
        db.session.rollback()
        flash('An error occurred. Venue ' + data.name + ' could not be listed.')
  finally:
        db.session.close()
        return render_template('pages/home.html')
  # on successful db insert, flash success
  
  # TODO: on unsuccessful db insert, flash an error instead.
  # e.g., 
  # see: http://flask.pocoo.org/docs/1.0/patterns/flashing/
  return render_template('pages/home.html')

@app.route('/venues/<venue_id>', methods=['DELETE'])
def delete_venue(venue_id):
  # TODO: Complete this endpoint for taking a venue_id, and using
  # SQLAlchemy ORM to delete a record. Handle cases where the session commit could fail.
  # CHECK
  try:
    Venue.query.filter_by(id=venue_id).delete()
    db.session.commit()
    return {"success": True}, 200
  except:
        db.session.rollback()
        flash('An error occurred. Venue ' + data.name + ' could not be Deleted.')
  finally:
        db.session.close()
  # BONUS CHALLENGE: Implement a button to delete a Venue on a Venue Page, have it so that
  # clicking that button delete it from the db then redirect the user to the homepage
  return None

#  Artists
#  ----------------------------------------------------------------
@app.route('/artists')
def artists():
  # TODO: replace with real data returned from querying the database
  # CHECK
  artists = Artist.query.all()
  return render_template('pages/artists.html', artists=artists)

@app.route('/artists/search', methods=['POST'])
def search_artists():
  # TODO: implement search on artists with partial string search. Ensure it is case-insensitive.
  # seach for "A" should return "Guns N Petals", "Matt Quevado", and "The Wild Sax Band".
  # search for "band" should return "The Wild Sax Band".
  # CHECK
  search_term = request.form.get('search_term', '')
  artists = Artist.query.filter(Artist.name.ilike(f"%{search_term}%")).all()
  data = []
  for artist in artists:
    data.append({
      "id": artist.id,
      "name": artist.name,
      "num_upcoming_shows": artist.upcoming_shows_count,
    })
  response = {
    "count": len(data),
    "data": data
  }
  return render_template('pages/search_artists.html', results=response, search_term=search_term)

@app.route('/artists/<int:artist_id>')
def show_artist(artist_id):
  # shows the artist page with the given artist_id
  # TODO: replace with real artist data from the artist table, using artist_id
  # CHECK
  data = Artist.query.get(artist_id)
  return render_template('pages/show_artist.html', artist=data)

#  Update
#  ----------------------------------------------------------------
@app.route('/artists/<int:artist_id>/edit', methods=['GET'])
def edit_artist(artist_id):
  artist = Artist.query.get(artist_id)
  form = ArtistForm(obj=artist)
  # TODO: populate form with fields from artist with ID <artist_id>
  # CHECK
  return render_template('forms/edit_artist.html', form=form, artist=artist)

@app.route('/artists/<int:artist_id>/edit', methods=['POST'])
def edit_artist_submission(artist_id):
  # TODO: take values from the form submitted, and update existing
  # artist record with ID <artist_id> using the new attributes
  # CHECK
  try:  
        artist = Artist.query.get(artist_id)
        genres_list = request.form.getlist('genres')
        artist.name=request.form['name']
        artist.city=request.form['city']
        artist.state=request.form['state']
        artist.phone=request.form['phone']
        artist.genres=genres_list
        artist.facebook_link=request.form['facebook_link']
        artist.image_link=request.form['image_link']
        artist.website_link=request.form['website_link']
        artist.seeking_venue=request.form.get("seeking_venue") == "y"
        artist.seeking_description=request.form['seeking_description']
        db.session.commit()
        flash('Artist ' + request.form['name'] + ' was successfully updated!')
  except:
        db.session.rollback()
        flash('There was an Error updating ' + request.form['name'] + '!')
  finally:
        db.session.close()
            
  return redirect(url_for('show_artist', artist_id=artist_id))

@app.route('/venues/<int:venue_id>/edit', methods=['GET'])
def edit_venue(venue_id):
  venue = Venue.query.get(venue_id)
  form = VenueForm(obj=venue)
  
  # TODO: populate form with values from venue with ID <venue_id>
  #CHECK
  return render_template('forms/edit_venue.html', form=form, venue=venue)

@app.route('/venues/<int:venue_id>/edit', methods=['POST'])
def edit_venue_submission(venue_id):
  # TODO: take values from the form submitted, and update existing
  # venue record with ID <venue_id> using the new attributes
  # CHECK
  try:  
        venue = Venue.query.get(venue_id)
        genres_list = request.form.getlist('genres')
        venue.name=request.form['name']
        venue.city=request.form['city']
        venue.state=request.form['state']
        venue.phone=request.form['phone']
        venue.address=request.form['address']
        venue.genres=genres_list
        venue.facebook_link=request.form['facebook_link']
        venue.image_link=request.form['image_link']
        venue.website_link=request.form['website_link']
        venue.seeking_talent=request.form.get("seeking_talent") == "y"
        venue.seeking_description=request.form['seeking_description']
        db.session.commit()
        flash('Venue ' + request.form['name'] + ' was successfully updated!')
  except:
        db.session.rollback()
        flash('There was an Error updating ' + request.form['name'] + '!')
  finally:
        db.session.close()

  return redirect(url_for('show_venue', venue_id=venue_id))

#  Create Artist
#  ----------------------------------------------------------------

@app.route('/artists/create', methods=['GET'])
def create_artist_form():
  form = ArtistForm()
  return render_template('forms/new_artist.html', form=form)

@app.route('/artists/create', methods=['POST'])
def create_artist_submission():
  # called upon submitting the new artist listing form
  # TODO: insert form data as a new Venue record in the db, instead
  # TODO: modify data to be the data object returned from db insertion
  # on successful db insert, flash success
  # TODO: on unsuccessful db insert, flash an error instead.
  # e.g., flash('An error occurred. Artist ' + data.name + ' could not be listed.')
  # CHECK
  try:
        genres_list = request.form.getlist('genres')
        artist = Artist(
          name=request.form['name'],
          city=request.form['city'],
          state=request.form['state'],
          phone=request.form['phone'],
          genres=genres_list,
          facebook_link=request.form['facebook_link'],
          image_link=request.form['image_link'],
          website_link=request.form['website_link'],
          seeking_venue=request.form.get("seeking_venue") == "y",
          seeking_description=request.form['seeking_description'],
        )
        db.session.add(artist)
        db.session.commit()
        flash('Artist ' + request.form['name'] + ' was successfully listed!')
  except:
        db.session.rollback()
        flash('An error occurred. Artist ' + data.name + ' could not be listed.')
  finally:
        db.session.close()
        return render_template('pages/home.html')
  


#  Shows
#  ----------------------------------------------------------------

@app.route('/shows')
def shows():
  # displays list of shows at /shows
  # TODO: replace with real venues data.
  shows = Show.query.all()
  data = []
  for show in shows:
    data.append({
      "venue_id": show.venue_id,
      "venue_name": show.venue.name,
      "artist_id": show.artist_id,
      "artist_name": show.artist.name,
      "artist_image_link": show.artist.image_link,
      "start_time": show.start_time.isoformat(timespec='milliseconds').replace('+00:00', 'Z')
    })
  return render_template('pages/shows.html', shows=data)

@app.route('/shows/create')
def create_shows():
  # renders form. do not touch.
  form = ShowForm()
  return render_template('forms/new_show.html', form=form)

@app.route('/shows/create', methods=['POST'])
def create_show_submission():
  # called to create new shows in the db, upon submitting new show listing form
  # TODO: insert form data as a new Show record in the db, instead
  # TODO: on unsuccessful db insert, flash an error instead.
  # e.g., flash('An error occurred. Show could not be listed.')
  # see: http://flask.pocoo.org/docs/1.0/patterns/flashing/
  try:
        artist_id = request.form['artist_id']
        venue_id = request.form['venue_id']
        start_time = request.form['start_time']
        show = Show(
          artist_id=artist_id,
          venue_id=venue_id,
          start_time=start_time
        )
        db.session.add(show)
        venue = Venue.query.get(venue_id)
        artist = Artist.query.get(artist_id)

        now = datetime.now(timezone.utc)
        start_time_utc = datetime.fromisoformat(start_time).replace(tzinfo=timezone.utc)

        if start_time_utc >= now:
            venue.upcoming_shows.append({
              "artist_id": artist_id,
              "artist_name": artist.name,
              "artist_image_link": artist.image_link,
              "start_time": start_time
            })
            flag_modified(venue, "upcoming_shows")
            venue.upcoming_shows_count = venue.upcoming_shows_count + 1
            artist.upcoming_shows.append({
              "artist_id": venue_id,
              "artist_name": venue.name,
              "venue_image_link": venue.image_link,
              "start_time": start_time
            })
            flag_modified(artist, "upcoming_shows")
            artist.upcoming_shows_count = artist.upcoming_shows_count + 1
        else:
            venue.past_shows.append({
              "artist_id": artist_id,
              "artist_name": artist.name,
              "artist_image_link": artist.image_link,
              "start_time": start_time
            })
            flag_modified(venue, "past_shows")
            venue.past_shows_count = venue.past_shows_count + 1
            artist.past_shows.append({
              "artist_id": venue_id,
              "artist_name": venue.name,
              "venue_image_link": venue.image_link,
              "start_time": start_time
            })
            flag_modified(artist, "past_shows")
            artist.past_shows_count = artist.past_shows_count + 1
        
        db.session.commit()
        flash('Show was successfully listed!')
  except Exception as e:
        db.session.rollback()
        print(e)
        flash('An error occurred. Show could not be listed.')
  finally:
        db.session.close()
        return render_template('pages/home.html')

@app.errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@app.errorhandler(500)
def server_error(error):
    return render_template('errors/500.html'), 500


if not app.debug:
    file_handler = FileHandler('error.log')
    file_handler.setFormatter(
        Formatter('%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]')
    )
    app.logger.setLevel(logging.INFO)
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.info('errors')

#----------------------------------------------------------------------------#
# Launch.
#----------------------------------------------------------------------------#

# Default port:
if __name__ == '__main__':
    app.run()

# Or specify port manually:
'''
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
'''
