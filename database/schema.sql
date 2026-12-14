-- TripWise AI — MySQL 8.0 Schema (Compatible with Aiven & Railway MySQL)
-- Run this script if initializing a cloud MySQL database manually,
-- or let SQLAlchemy auto-create tables on backend startup.

CREATE DATABASE IF NOT EXISTS tripwise_ai
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE tripwise_ai;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  default_dietary VARCHAR(32) DEFAULT 'Veg',
  default_travel_style VARCHAR(32) DEFAULT 'Couple',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS trips (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  share_slug VARCHAR(32) NOT NULL UNIQUE,
  title VARCHAR(200) NOT NULL,
  origin_city VARCHAR(120) NOT NULL,
  destination VARCHAR(120) NOT NULL,
  destination_state VARCHAR(120) NULL,
  destination_lat DOUBLE NOT NULL,
  destination_lon DOUBLE NOT NULL,
  start_date DATE NULL,
  duration_days INT NOT NULL,
  budget_inr INT NOT NULL,
  travellers INT NOT NULL DEFAULT 2,
  travel_style VARCHAR(32) NOT NULL,
  dietary_preference VARCHAR(32) NOT NULL,
  interests JSON NOT NULL,
  places_data JSON NOT NULL,
  hotels_data JSON NOT NULL,
  restaurants_data JSON NOT NULL,
  itinerary_data JSON NOT NULL,
  budget_breakdown JSON NOT NULL,
  is_public BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_trips_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
  INDEX idx_trips_user (user_id),
  INDEX idx_trips_share_slug (share_slug),
  INDEX idx_trips_destination (destination)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS itinerary_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  trip_id INT NOT NULL,
  day_number INT NOT NULL,
  slot VARCHAR(24) NOT NULL,
  stop_order INT NOT NULL,
  place_id VARCHAR(80) NOT NULL,
  place_name VARCHAR(200) NOT NULL,
  category VARCHAR(80) NOT NULL,
  lat DOUBLE NOT NULL,
  lon DOUBLE NOT NULL,
  estimated_cost_inr INT NOT NULL DEFAULT 0,
  duration_mins INT NOT NULL DEFAULT 90,
  travel_distance_km DOUBLE NOT NULL DEFAULT 0,
  travel_time_mins DOUBLE NOT NULL DEFAULT 0,
  is_indoor BOOLEAN NOT NULL DEFAULT FALSE,
  notes TEXT NULL,
  CONSTRAINT fk_items_trip FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE,
  INDEX idx_items_trip_day (trip_id, day_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chat_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  trip_id INT NOT NULL,
  role VARCHAR(20) NOT NULL,
  content TEXT NOT NULL,
  referenced_place_ids JSON NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_chat_trip FOREIGN KEY (trip_id) REFERENCES trips(id) ON DELETE CASCADE,
  INDEX idx_chat_trip (trip_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
