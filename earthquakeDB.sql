IF NOT EXISTS (SELECT * FROM sys.databases WHERE name='EarthquakeDB')
BEGIN
    CREATE DATABASE EarthquakeDB;
END
GO

USE EarthquakeDB;
GO

IF NOT EXISTS (SELECT * FROM sys.tables WHERE name='global_earthquakes')
BEGIN
    CREATE TABLE global_earthquakes (
        id VARCHAR(100) PRIMARY KEY,
        event_date DATE NOT NULL,
        event_time TIME NOT NULL,
        region VARCHAR(100),
        place VARCHAR(255),
        latitude FLOAT,
        longitude FLOAT,
        depth FLOAT,
        magnitude DECIMAL(3,1),
        severity VARCHAR(50),
        loaded DATETIME DEFAULT GETDATE()
    );
END
GO

SELECT TOP 10 * FROM global_earthquakes 
ORDER BY event_date DESC, event_time DESC;

SELECT severity AS Severity, COUNT(*) AS Count, MAX(magnitude) AS MaxMagnitude FROM global_earthquakes 
GROUP BY severity 
ORDER BY MaxMagnitude DESC;

SELECT COUNT(*) AS TotalRecords FROM global_earthquakes;