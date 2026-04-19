# -*- coding: utf-8 -*-
"""
Created on Thu Apr 16 09:47:48 2026

@author: brhur
"""

'''
As a consultant working for a real estate start-up, you have collected Airbnb listing data from various sources to investigate the short-term rental market in New York. You'll analyze this data to provide insights on private rooms to the real estate company.

There are three files in the data folder: airbnb_price.csv, airbnb_room_type.xlsx, airbnb_last_review.tsv.

What are the dates of the earliest and most recent reviews?

How many of the listings are private rooms?

What is the average listing price for all rooms (rounded to the nearest penny)?

Combine these four values into one tibble called review_dates with four columns: first_reviewed, last_reviewed, nb_private_rooms, and avg_price. The tibble should only contain one row of values.
'''

# Import packages
import pandas as pd
import matplotlib.pyplot as plt
import math
import seaborn as sns


# Read in data
price = pd.read_csv("./airbnb_price.csv")
room_type = pd.read_excel("./airbnb_room_type.xlsx")
reviews = pd.read_csv("./airbnb_last_review.tsv", sep= "\t", parse_dates= ['last_review'])

# Full join
airbnb_data = pd.merge(left = price, right = room_type, how = "outer", on = "listing_id")
airbnb_data = pd.merge(left = airbnb_data, right = reviews, how = "outer", on = "listing_id")

# EDA
airbnb_data.describe(include = "all")
airbnb_data.info()
airbnb_data.head()
airbnb_data.tail()

# Fill NAs
airbnb_data.isnull().sum()
airbnb_data.description = airbnb_data.description.fillna("no description provided")
airbnb_data.host_name = airbnb_data.host_name.fillna("no name given")
airbnb_data.isnull().sum()

# Split nbhood_full
airbnb_data[['borough', 'city']] = airbnb_data["nbhood_full"].str.split(', ',n= 1, expand=True)

# "Remove dollars
airbnb_data["price"] = airbnb_data["price"].str.replace("dollars", "")

# Change room_type to lower
airbnb_data.room_type = airbnb_data.room_type.str.lower()

# Change data types
airbnb_data = airbnb_data.assign(price=airbnb_data.price.astype('float'), room_type = airbnb_data.room_type.astype('category'))

airbnb_data.last_review = pd.to_datetime(airbnb_data['last_review']).dt.date

# Drop price = 0
airbnb_data = airbnb_data.query('price > 0.00')

# EDA Visualization
room_count = airbnb_data.room_type.value_counts()
fig, ax = plt.subplots()
ax.bar_label(ax.bar(x= room_count.index, height= room_count.values))
fig.suptitle("Count of Room Types", size = 12)
ax.xaxis.set_label_text("Room Type")
ax.set_ylim(0, 14000)

borough_count = airbnb_data.borough.value_counts()
fig, ax = plt.subplots()
ax.bar_label(ax.bar(x= borough_count.index, height= borough_count.values))
fig.suptitle("Count of Boroughs", size = 12)
ax.xaxis.set_label_text("Borough")

bins = int(math.sqrt(len(airbnb_data.price)))
sns.histplot(airbnb_data.price, bins = bins, kde = True)

# Price stats
airbnb_data.price.describe()[1]

# Drop price = 0
airbnb_data = airbnb_data.query('price > 0.00')

# What are the dates of the earliest and most recent reviews?
first_review = airbnb_data.last_review.min()
last_review = airbnb_data.last_review.max()

#How many of the listings are private rooms?
nb_private_rooms = len(airbnb_data[airbnb_data.room_type == 'private room'])

# What is the average listing price for all rooms (rounded to the nearest penny)?
avg_price = round(airbnb_data.price.describe().iloc[1], 2)

review_dates = pd.DataFrame(data = [{
    'first_review': first_review, 
    'last_review': last_review, 
    'nb_private_rooms': nb_private_rooms, 
    'avg_price': avg_price
    }])

airbnb_data.to_excel('airbnb_data_python.xlsx', index = False)

from pyproj import Transformer
