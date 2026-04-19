"
As a consultant working for a real estate start-up, you have collected Airbnb listing data from various sources to investigate the short-term rental market in New York. You'll analyze this data to provide insights on private rooms to the real estate company.

There are three files in the data folder: airbnb_price.csv, airbnb_room_type.xlsx, airbnb_last_review.tsv.

What are the dates of the earliest and most recent reviews?

How many of the listings are private rooms?

What is the average listing price for all rooms (rounded to the nearest penny)?

Combine these four values into one tibble called review_dates with four columns: first_reviewed, last_reviewed, nb_private_rooms, and avg_price. The tibble should only contain one row of values.
"

library(tidyverse)
library(readxl)
library(semTools)

# Read in data
reviews <- read_tsv("airbnb_last_review.tsv")
price <- read_csv("airbnb_price.csv")
room_type <- read_excel("airbnb_room_type.xlsx")

# join data sets
airbnb_data <- full_join(reviews, price, by = "listing_id")
airbnb_data <- full_join(airbnb_data, room_type, by = "listing_id")

#eda
summary(airbnb_data)

# change dataypes and cleaning
airbnb_data <- airbnb_data %>% 
     mutate(listing_id = as.character(listing_id),
            price = str_remove(price, "dollars"),
            price = as.numeric(price),
            room_type = as.factor(room_type),
            room_type = tolower(room_type),
            last_review = as.Date(last_review, format = "%B %d %Y"))

# string split
airbnb_data <- airbnb_data %>% 
     separate_wider_delim(cols = nbhood_full, delim = ", ", names = c("borough", "city"), too_many = "merge")

# Filter out listings for $0
airbnb_data <- airbnb_data %>% 
     filter(price != 0)

# EDA
airbnb_data %>% 
     ggplot(aes(room_type, fill = room_type)) +
     geom_bar(stat = "count") +
     theme_minimal()

airbnb_data %>% 
     ggplot(aes(borough, fill = borough)) +
     geom_bar(stat = "count") +
     theme_minimal()

airbnb_data %>% 
     ggplot(aes(price)) +
     geom_histogram() +
     theme_minimal()

# Descriptive stats
airbnb_data %>% 
     summarize(mean_price = mean(price),
               median_price = median(price),
               IQR = IQR(price),
               min = min(price),
               max = max(price))

#Skew and Kurtosis
skew(airbnb_data$price)
kurtosis(airbnb_data$price)

#Sum NA rows
sum(is.na(airbnb_data))

#Find NA rows
airbnb_data[!complete.cases(airbnb_data),]

airbnb_data <- airbnb_data %>% 
     replace_na(list(host_name = "no name given", description = 'no description given'))

sum(is.na(airbnb_data))

'What are the dates of the earliest and most recent reviews?'

first_reviewed <- min(airbnb_data$last_review)
last_reviewed <- max(airbnb_data$last_review)                          

nb_private_rooms <- airbnb_data %>% 
     filter(room_type == "private room") %>% 
     nrow()

avg_price <- round(mean(airbnb_data$price), 2)

review_dates <- tibble(first_reviewed = first_reviewed, last_reviewed = last_reviewed, nb_private_rooms = nb_private_rooms, avg_price = avg_price)

install.packages("writexl")
library(writexl)

write_xlsx(airbnb_data, "airbnb_data_R.xlsx")

