# Training SQL review: all 480 pairs

Automatic structural comparison, not verified error classification. Categories overlap. Equivalent drafts may already be correct. Reference SQL may conflict with question wording. No database execution was performed.

|Structural change|Pairs|
|---|---:|
|JOIN|194|
|DISTINCT|38|
|Negation|40|
|Other / potentially equivalent|177|
|GROUP BY|68|
|Aggregates|104|
|Set operations|35|
|HAVING|31|
|LIMIT|34|
|ORDER BY|32|
## 1. train-adc8bb4c90469db1

Source: mp3_sql/data/train_memory.jsonl line 1

What are the first names of the teachers who teach grade 1?

Structural comparison: JOIN: 0 -> 1; DISTINCT: 0 -> 1

Draft:
```sql
SELECT FirstName
FROM teachers
WHERE Grade = 1;
```

Reference:
```sql
SELECT DISTINCT T2.firstname FROM list AS T1 JOIN teachers AS T2 ON T1.classroom  =  T2.classroom WHERE grade  =  1
```

## 2. train-b596fbe01f7d29df

Source: mp3_sql/data/train_memory.jsonl line 2

What is the total number of purchases for members with level 6?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS total_purchases
FROM purchase
WHERE Level = 6;
```

Reference:
```sql
SELECT count(*) FROM purchase AS T1 JOIN member AS T2 ON T1.member_id  =  T2.member_id WHERE T2.level  =  6
```

## 3. train-18e61e0b51d41d9f

Source: mp3_sql/data/train_memory.jsonl line 3

How many exhibitions have a attendance more than 100 or have a ticket price below 10?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS total
FROM exhibition
WHERE (Attendance > 100 OR Ticket_Price < 10);
```

Reference:
```sql
SELECT count(*) FROM exhibition_record AS T1 JOIN exhibition AS T2 ON T1.exhibition_id  =  T2.exhibition_id WHERE T1.attendance  >  100 OR T2.ticket_price  <  10
```

## 4. train-c73cc50378dfdfba

Source: mp3_sql/data/train_memory.jsonl line 4

How many products have their color described as 'white' or have a characteristic with the name 'hot'?

Structural comparison: JOIN: 0 -> 3; Negation: 1 -> 0

Draft:
```sql
SELECT COUNT(*) 
FROM Products 
WHERE product_description LIKE '%white%' OR 
      (SELECT characteristic_name FROM Product_Characteristics 
       WHERE product_characteristic_value = 'hot') IS NOT NULL;
```

Reference:
```sql
SELECT count(*) FROM products AS t1 JOIN product_characteristics AS t2 ON t1.product_id  =  t2.product_id JOIN CHARACTERISTICS AS t3 ON t2.characteristic_id  =  t3.characteristic_id JOIN ref_colors AS t4 ON t1.color_code  =  t4.color_code WHERE t4.color_description  =  "white" OR t3.characteristic_name  =  "hot"
```

## 5. train-94eb85746e51b3f9

Source: mp3_sql/data/train_memory.jsonl line 5

Show all the distinct institution types.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT DISTINCT Type
FROM Institution;
```

Reference:
```sql
SELECT DISTINCT TYPE FROM institution
```

## 6. train-a3f7406d5abebff2

Source: mp3_sql/data/train_memory.jsonl line 6

What are the names of perpetrators whose country is not "China"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT people.Name
FROM people
JOIN perpetrator ON people.People_ID = perpetrator.People_ID
WHERE perpetrator.Country != 'China';
```

Reference:
```sql
SELECT T1.Name FROM people AS T1 JOIN perpetrator AS T2 ON T1.People_ID  =  T2.People_ID WHERE T2.Country != "China"
```

## 7. train-586a26b875816fb7

Source: mp3_sql/data/train_memory.jsonl line 7

In what year was the most degrees conferred?

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['sum']

Draft:
```sql
SELECT Year
FROM degrees
ORDER BY Degrees DESC
LIMIT 1;
```

Reference:
```sql
SELECT YEAR FROM degrees GROUP BY YEAR ORDER BY sum(degrees) DESC LIMIT 1
```

## 8. train-594f7846a27cf8de

Source: mp3_sql/data/train_memory.jsonl line 8

Show the accelerator names and supporting operating systems that are not compatible with the browser named 'Opera'.

Structural comparison: JOIN: 1 -> 2; Set operations: 0 -> 1

Draft:
```sql
SELECT accelerator.name, accelerator.operating_system
FROM Web_client_accelerator accelerator
JOIN accelerator_compatible_browser on accelerator.id = accelerator_compatible_browser.accelerator_id
WHERE browser.name = 'Opera'
AND accelerator_compatible_browser.compatible_since_year IS NULL;
```

Reference:
```sql
SELECT name ,  operating_system FROM web_client_accelerator EXCEPT SELECT T1.name ,  T1.operating_system FROM web_client_accelerator AS T1 JOIN accelerator_compatible_browser AS T2 ON T2.accelerator_id  =  T1.id JOIN browser AS T3 ON T2.browser_id  =  T3.id WHERE T3.name  =  'Opera'
```

## 9. train-a441b48eb189d11e

Source: mp3_sql/data/train_memory.jsonl line 9

What is the average age for all managers?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(manager.Age) AS average_age
FROM manager;
```

Reference:
```sql
SELECT avg(Age) FROM manager
```

## 10. train-743fdd71f2669e0f

Source: mp3_sql/data/train_memory.jsonl line 10

Show the description of the transaction type that occurs most frequently.

Structural comparison: JOIN: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT transaction_type_description
FROM Ref_Transaction_Types
GROUP BY transaction_type_code
ORDER BY transaction_type_code
DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.transaction_type_description FROM Ref_Transaction_Types AS T1 JOIN TRANSACTIONS AS T2 ON T1.transaction_type_code  =  T2.transaction_type_code GROUP BY T1.transaction_type_code ORDER BY COUNT(*) DESC LIMIT 1
```

## 11. train-54ae97fe0ce56263

Source: mp3_sql/data/train_memory.jsonl line 11

List the name, location, mascot for all schools.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT School_name, Location, Mascot FROM School;
```

Reference:
```sql
SELECT school_name ,  LOCATION ,  mascot FROM school
```

## 12. train-58bcf7cb46f91a5c

Source: mp3_sql/data/train_memory.jsonl line 12

Show the name of storms which don't have affected region in record.

Structural comparison: Negation: 0 -> 1

Draft:
```sql
SELECT storm.Name
FROM storm
WHERE storm.Region_id IS NULL;
```

Reference:
```sql
SELECT name FROM storm WHERE storm_id NOT IN (SELECT storm_id FROM affected_region)
```

## 13. train-a35319d2c5cc53f2

Source: mp3_sql/data/train_memory.jsonl line 13

What are the songs in volumes with more than 1 week on top?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT v.Song
FROM volume v
WHERE v.Weeks_on_Top > 1;
```

Reference:
```sql
SELECT Song FROM volume WHERE Weeks_on_Top  >  1
```

## 14. train-8e30ecf7769c57ee

Source: mp3_sql/data/train_memory.jsonl line 14

Show the names of customers who use Credit Card payment method and have more than 2 orders.

Structural comparison: JOIN: 0 -> 1; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
WHERE Customers.customer_payment_method_code = 'Credit Card' AND Customers.customer_orders > 2;
```

Reference:
```sql
SELECT T1.customer_name FROM customers AS T1 JOIN customer_orders AS T2 ON T1.customer_id  =  T2.customer_id WHERE T1.payment_method_code  =  'Credit Card' GROUP BY T1.customer_id HAVING count(*)  >  2
```

## 15. train-5f36a874df0ce42d

Source: mp3_sql/data/train_memory.jsonl line 15

What is the least common media type in all tracks?

Structural comparison: JOIN: 0 -> 1; HAVING: 1 -> 0; Aggregates: ['COUNT', 'COUNT'] -> ['COUNT']

Draft:
```sql
SELECT MediaTypeId
FROM Track
WHERE MediaTypeId IN (
    SELECT MediaTypeId
    FROM Track
    GROUP BY MediaTypeId
    HAVING COUNT(*) = (SELECT COUNT(*) FROM Track)
)
ORDER BY MediaTypeId ASC
LIMIT 1;
```

Reference:
```sql
SELECT T1.Name FROM MEDIATYPE AS T1 JOIN TRACK AS T2 ON T1.MediaTypeId  =  T2.MediaTypeId GROUP BY T2.MediaTypeId ORDER BY COUNT(*) ASC LIMIT 1
```

## 16. train-813608cd7eac6c1c

Source: mp3_sql/data/train_memory.jsonl line 16

What are all the songs in albums under label "Universal Music Group"?

Structural comparison: JOIN: 28 -> 2

Draft:
```sql
SELECT Songs.Title
FROM Albums
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists.AlbumId
JOIN Tracklists ON Albums.AId = Tracklists.AlbumId
JOIN Albums ON Albums.AId = Tracklists
```

Reference:
```sql
SELECT T3.title FROM albums AS T1 JOIN tracklists AS T2 ON T1.aid  =  T2.albumid JOIN songs AS T3 ON T2.songid  =  T3.songid WHERE t1.label  =  "Universal Music Group"
```

## 17. train-eb21c76293f3be8f

Source: mp3_sql/data/train_memory.jsonl line 17

Find the city that hosted the most events.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT hosting_city.Host_City
FROM hosting_city
JOIN city ON hosting_city.Host_City = city.City_ID
ORDER BY city.Regional_Population DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.city FROM city AS T1 JOIN hosting_city AS T2 ON T1.city_id  =  T2.host_city GROUP BY T2.host_city ORDER BY count(*) DESC LIMIT 1
```

## 18. train-089c94c444974247

Source: mp3_sql/data/train_memory.jsonl line 18

How many people are older than every engineer?

Structural comparison: Aggregates: ['COUNT', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX', 'MAX'] -> ['count', 'max']

Draft:
```sql
SELECT COUNT(*) 
FROM Person 
WHERE age > (SELECT age 
          FROM PersonFriend 
          WHERE friend = Person.name 
          AND year = (SELECT MAX(year) FROM PersonFriend 
                    WHERE friend = Person.name 
                    AND year = (SELECT MAX(year) FROM PersonFriend 
                          WHERE friend = Person.name 
                          AND year = (SELECT MAX(year) FROM PersonFriend 
                                    WHERE friend = Person.name 
                                    AND year = (SELECT MAX(year) FROM PersonFriend 
                                          WHERE friend = Person.name 
                                          AND year = (SELECT MAX(year) FROM PersonFriend 
                                                WHERE friend = Person.name 
                                                AND year = (SELECT MAX(year) FROM PersonFriend 
                                                      WHERE friend = Person.name 
                                                      AND year = (SELECT MAX(year) FROM PersonFriend 
                                                            WHERE friend = Person.name 
                                                            AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                  WHERE friend = Person.name 
                                                                  AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                        WHERE friend = Person.name 
                                                                        AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                          WHERE friend = Person.name 
                                                                                          AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                    WHERE friend = Person.name 
                                                                                                    AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                          WHERE friend = Person.name 
                                                                                                          AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                                WHERE friend = Person.name 
                                                                                                                AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                                      WHERE friend = Person.name 
                                                                                                                      AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                                            WHERE friend = Person.name 
                                                                                                                            AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                                                  WHERE friend = Person.name 
                                                                                                                                  AND year = (SELECT MAX(year) FROM PersonFriend 
                                                                                                                                        WHERE friend = Person.name
```

Reference:
```sql
SELECT count(*) FROM Person WHERE age  >  (SELECT max(age) FROM person WHERE job  =  'engineer')
```

## 19. train-35ad911efe8a7773

Source: mp3_sql/data/train_memory.jsonl line 19

Show names of pilots that have more than one record.

Structural comparison: Aggregates: ['COUNT'] -> ['COUNT', 'COUNT']

Draft:
```sql
SELECT pilot.Pilot_name
FROM pilot
JOIN pilot_record ON pilot.Pilot_ID = pilot_record.Pilot_ID
GROUP BY pilot.Pilot_name
HAVING COUNT(pilot_record.Aircraft_ID) > 1;
```

Reference:
```sql
SELECT T2.Pilot_name ,  COUNT(*) FROM pilot_record AS T1 JOIN pilot AS T2 ON T1.pilot_ID  =  T2.pilot_ID GROUP BY T2.Pilot_name HAVING COUNT(*)  >  1
```

## 20. train-fa7b46e1fbdb6cdd

Source: mp3_sql/data/train_memory.jsonl line 20

What are the names of customers who use payment method "Cash"?

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
JOIN Customer_Addresses ON Customers.customer_id = Customer_Addresses.customer_id
JOIN Customer_Contact_Channels ON Customer_Addresses.address_id = Customer_Contact_Channels.address_id
WHERE Customer_Contact_Channels.payment_method = 'Cash';
```

Reference:
```sql
SELECT customer_name FROM customers WHERE payment_method  =  "Cash"
```

## 21. train-303afa601d668131

Source: mp3_sql/data/train_memory.jsonl line 21

Show different occupations along with the number of players in each occupation.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT player.Occasion, COUNT(player.Occasion) AS number_of_players
FROM player
GROUP BY player.Occasion;
```

Reference:
```sql
SELECT Occupation ,  COUNT(*) FROM player GROUP BY Occupation
```

## 22. train-fb7d76b0168a3c2c

Source: mp3_sql/data/train_memory.jsonl line 22

Return the flag that is most common among all ships.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Flag
FROM captain
WHERE Ship_ID = (SELECT Ship_ID FROM Ship ORDER BY Flag DESC LIMIT 1);
```

Reference:
```sql
SELECT flag FROM ship GROUP BY flag ORDER BY count(*) DESC LIMIT 1
```

## 23. train-fc28953ffd539fd4

Source: mp3_sql/data/train_memory.jsonl line 23

What is the id and last name of the driver who participated in the most races after 2010?

Structural comparison: GROUP BY: 0 -> 1

Draft:
```sql
SELECT drivers.driverId, drivers.surname
FROM drivers
JOIN qualifying ON drivers.driverId = qualifying.driverId
JOIN races ON qualifying.raceId = races.raceId
WHERE races.year >= 2010
ORDER BY COUNT(races.raceId) DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.driverid ,  T1.surname FROM drivers AS T1 JOIN results AS T2 ON T1.driverid  =  T2.driverid JOIN races AS T3 ON T2.raceid = T3.raceid WHERE T3.year > 2010 GROUP BY T1.driverid ORDER BY count(*) DESC LIMIT 1
```

## 24. train-9cf8e0b5b510276c

Source: mp3_sql/data/train_memory.jsonl line 24

Show all information about each body builder.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Body_Builder_ID, People_ID, Snatch, Clean_Jerk, Total FROM body_builder;
```

Reference:
```sql
SELECT * FROM body_builder
```

## 25. train-31512a95817aaf41

Source: mp3_sql/data/train_memory.jsonl line 25

How many journalists are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS journalists
FROM journalist;
```

Reference:
```sql
SELECT count(*) FROM journalist
```

## 26. train-b21519e5accb137e

Source: mp3_sql/data/train_memory.jsonl line 26

Count the number of users that are logged in.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS users_logged_in
FROM Users
WHERE user_login = 'logged_in';
```

Reference:
```sql
SELECT count(*) FROM users WHERE user_login  =  1
```

## 27. train-b76819b91b4509ed

Source: mp3_sql/data/train_memory.jsonl line 27

what are the order id and customer id of the oldest order?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Orders.order_id, Customers.customer_id
FROM Orders
JOIN Customers ON Orders.customer_id = Customers.customer_id
WHERE Orders.date_order_placed IS MINUS NULL
ORDER BY Orders.date_order_placed ASC
LIMIT 1;
```

Reference:
```sql
SELECT order_id ,  customer_id FROM orders ORDER BY date_order_placed LIMIT 1
```

## 28. train-3d237f22a9675815

Source: mp3_sql/data/train_memory.jsonl line 28

Show all locations and the number of gas stations in each location ordered by the count.

Structural comparison: Aggregates: ['COUNT'] -> ['count', 'count']

Draft:
```sql
SELECT Location, COUNT(Station_ID) AS Gas_Stations
FROM gas_station
GROUP BY Location
ORDER BY Gas_Stations;
```

Reference:
```sql
SELECT LOCATION ,  count(*) FROM gas_station GROUP BY LOCATION ORDER BY count(*)
```

## 29. train-9a6b23dfc463bcbd

Source: mp3_sql/data/train_memory.jsonl line 29

Show the minimum, average, maximum order quantity of all invoices.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT MIN(Order_Quantity), AVG(Order_Quantity), MAX(Order_Quantity)
FROM Invoices;
```

Reference:
```sql
SELECT min(Order_Quantity) ,  avg(Order_Quantity) ,  max(Order_Quantity) FROM INVOICES
```

## 30. train-ab2329ba85fdb84e

Source: mp3_sql/data/train_memory.jsonl line 30

Show the distinct venues of debates

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Venue
FROM debate
```

Reference:
```sql
SELECT DISTINCT Venue FROM debate
```

## 31. train-86c3448c73cdca38

Source: mp3_sql/data/train_memory.jsonl line 31

List the names of mountains that do not have any climber.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT mountain.Name
FROM mountain
WHERE mountain.Mountain_ID NOT IN (
    SELECT Mountain_ID
    FROM climber
    WHERE climber.Country = 'Unknown'
);
```

Reference:
```sql
SELECT Name FROM mountain WHERE Mountain_ID NOT IN (SELECT Mountain_ID FROM climber)
```

## 32. train-0fb3cf410fb95089

Source: mp3_sql/data/train_memory.jsonl line 32

For each denomination, return the denomination and the count of schools with that denomination.

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT school.denomination, COUNT(school.denomination) AS count
FROM school
JOIN school_details ON school.School_ID = school_details.School_ID
JOIN school_performance ON school.School_Id = school_performance.School_Id
GROUP BY school.denomination;
```

Reference:
```sql
SELECT Denomination ,  COUNT(*) FROM school GROUP BY Denomination
```

## 33. train-df72e84414697ee2

Source: mp3_sql/data/train_memory.jsonl line 33

From which hometowns did both people older than 23 and younger than 20 come from?

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT people.Hometown
FROM people
WHERE Age > 23 AND Age < 20;
```

Reference:
```sql
SELECT Hometown FROM people WHERE Age  >  23 INTERSECT SELECT Hometown FROM people WHERE Age  <  20
```

## 34. train-9293ef817b331af7

Source: mp3_sql/data/train_memory.jsonl line 34

Find the names of furnitures whose prices are lower than the highest price.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Name
FROM furniture
WHERE Num_of_Component < (SELECT MAX(Num_of_Component) FROM furniture)
```

Reference:
```sql
SELECT t1.name FROM furniture AS t1 JOIN furniture_manufacte AS t2 ON t1.Furniture_ID  =  t2.Furniture_ID WHERE t2.Price_in_Dollar  <  (SELECT max(Price_in_Dollar) FROM furniture_manufacte)
```

## 35. train-d2873f0d0a5ea67e

Source: mp3_sql/data/train_memory.jsonl line 35

Which fault log included the most number of faulty parts? List the fault log id, description and record time.

Structural comparison: GROUP BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Fault_Log.fault_log_entry_id, Fault_Log.fault_description, Fault_Log.fault_log_entry_datetime
FROM Fault_Log
JOIN Part_Faults ON Fault_Log.fault_log_entry_id = Part_Faults.fault_log_entry_id
WHERE Part_Faults.part_id IN (
    SELECT part_id
    FROM Parts
    WHERE chargeable_yn = 'N'
) ORDER BY Fault_Log.fault_log_entry_datetime DESC;
```

Reference:
```sql
SELECT T1.fault_log_entry_id ,  T1.fault_description ,  T1.fault_log_entry_datetime FROM Fault_Log AS T1 JOIN Fault_Log_Parts AS T2 ON T1.fault_log_entry_id  =  T2.fault_log_entry_id GROUP BY T1.fault_log_entry_id ORDER BY count(*) DESC LIMIT 1
```

## 36. train-57c32ae623679b63

Source: mp3_sql/data/train_memory.jsonl line 36

Find the number of distinct stages in claim processing.

Structural comparison: DISTINCT: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT Claims_Processing_Stages.Claim_Status_Name) AS distinct_stages
FROM Claims_Processing_Stages;
```

Reference:
```sql
SELECT count(*) FROM claims_processing_stages
```

## 37. train-d050f2a3853feb77

Source: mp3_sql/data/train_memory.jsonl line 37

What are the full names of customers who have accounts?

Structural comparison: DISTINCT: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Customers.customer_first_name, Customers.customer_last_name
FROM Customers
JOIN Accounts ON Customers.customer_id = Accounts.customer_id
WHERE Accounts.account_id IS NOT NULL;
```

Reference:
```sql
SELECT DISTINCT T1.customer_first_name ,  T1.customer_last_name FROM Customers AS T1 JOIN Accounts AS T2 ON T1.customer_id  =  T2.customer_id
```

## 38. train-5afcc5e9a99426be

Source: mp3_sql/data/train_memory.jsonl line 38

What is the cell phone number of the student whose address has the lowest monthly rental?

Structural comparison: JOIN: 2 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MIN'] -> []

Draft:
```sql
SELECT Students.cell_mobile_number
FROM Students
JOIN Student_Addresses ON Students.student_id = Student_Addresses.student_id
JOIN Addresses ON Student_Addresses.address_id = Addresses.address_id
WHERE Monthly_rental = (SELECT MIN(Monthly_rental) FROM Student_Addresses);
```

Reference:
```sql
SELECT T2.cell_mobile_number FROM Student_Addresses AS T1 JOIN Students AS T2 ON T1.student_id  =  T2.student_id ORDER BY T1.monthly_rental ASC LIMIT 1
```

## 39. train-8e744c3ba8667462

Source: mp3_sql/data/train_memory.jsonl line 39

Find the name of companies whose revenue is between 100 and 150.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Name
FROM Manufacturers
WHERE Revenue BETWEEN 100 AND 150;
```

Reference:
```sql
SELECT name FROM manufacturers WHERE revenue BETWEEN 100 AND 150
```

## 40. train-4e2af439dbd2e732

Source: mp3_sql/data/train_memory.jsonl line 40

Return the maximum and minimum population among all counties.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT MAX(Population), MIN(Population) FROM county;
```

Reference:
```sql
SELECT max(Population) ,  min(Population) FROM county
```

## 41. train-b7a8ef7d9c9897e6

Source: mp3_sql/data/train_memory.jsonl line 41

What is the average credit score for customers who have taken a loan?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT AVG(credit_score) AS average_credit_score
FROM customer
JOIN loan ON customer.cust_ID = loan.cust_ID
WHERE loan.branch_ID = bank.branch_ID
```

Reference:
```sql
SELECT avg(credit_score) FROM customer WHERE cust_id IN (SELECT cust_id FROM loan)
```

## 42. train-21a3c9b4de450380

Source: mp3_sql/data/train_memory.jsonl line 42

Find the ids and names of members who are under age 30 or with black membership card.

Structural comparison: JOIN: 1 -> 0; Negation: 1 -> 0

Draft:
```sql
SELECT member.Member_ID, member.Name
FROM member
JOIN happy_hour_member ON member.Member_ID = happy_hour_member.Member_ID
WHERE member.Age < 30 OR happy_hour_member.Total_amount IS NOT NULL;
```

Reference:
```sql
SELECT name ,  member_id FROM member WHERE Membership_card  =  'Black' OR age  <  30
```

## 43. train-8e8f5f32bf4bf6dc

Source: mp3_sql/data/train_memory.jsonl line 43

List the names of aircrafts and the number of times it won matches.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT aircraft.Aircraft, COUNT(airport_aircraft.Aircraft_ID) AS times_won
FROM aircraft
JOIN airport_aircraft ON aircraft.Aircraft_ID = airport_aircraft.Aircraft_ID
GROUP BY aircraft.Aircraft
```

Reference:
```sql
SELECT T1.Aircraft ,  COUNT(*) FROM aircraft AS T1 JOIN MATCH AS T2 ON T1.Aircraft_ID  =  T2.Winning_Aircraft GROUP BY T2.Winning_Aircraft
```

## 44. train-e1b5dfbc5ea4b463

Source: mp3_sql/data/train_memory.jsonl line 44

Show names of parties that does not have any members.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT party.Party_name
FROM party
WHERE party.Party_ID NOT IN (
    SELECT Party_ID
    FROM member
    WHERE Member_ID IS NULL
);
```

Reference:
```sql
SELECT party_name FROM party WHERE party_id NOT IN (SELECT party_id FROM Member)
```

## 45. train-47ae6a9ba238fadf

Source: mp3_sql/data/train_memory.jsonl line 45

Show the names of customers having an order with shipping method FedEx and order status Paid.

Structural comparison: JOIN: 2 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
JOIN Customer_Orders ON Customers.customer_id = Customer_Orders.customer_id
JOIN Order_Items ON Customer_Orders.order_id = Order_Items.order_id
WHERE Order_Items.item_order_quantity = 'FedEx' AND Order_Items.order_delivered_datetime IS NOT NULL AND Order_Items.order_delivered_datetime >= '2025-01-01' AND Order_Items.order_status_code = 'Paid';
```

Reference:
```sql
SELECT T1.customer_name FROM customers AS T1 JOIN customer_orders AS T2 ON T1.customer_id  =  T2.customer_id WHERE shipping_method_code  =  'FedEx' AND order_status_code  =  'Paid'
```

## 46. train-207fe7b5c5762bc0

Source: mp3_sql/data/train_memory.jsonl line 46

What are the themes of farm competitions sorted by year in ascending order?

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT competition_record.Theme
FROM competition_record
WHERE competition_record.Competition_ID IN (
    SELECT Competition_ID
    FROM competition_record
    JOIN farm_competition ON competition_record.Competition_ID = farm_competition.Competition_ID
    JOIN city ON farm_competition.Host_city_ID = city.City_ID
    ORDER BY year ASC
);
```

Reference:
```sql
SELECT Theme FROM farm_competition ORDER BY YEAR ASC
```

## 47. train-82fc0799128d044d

Source: mp3_sql/data/train_memory.jsonl line 47

What is the name of the stadium which held the most events?

Structural comparison: JOIN: 0 -> 1; GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> ['count']

Draft:
```sql
SELECT stadium.name
FROM stadium
WHERE stadium.Opening_year = (SELECT MAX(stadium.Opening_year) FROM stadium);
```

Reference:
```sql
SELECT t1.name FROM stadium AS t1 JOIN event AS t2 ON t1.id  =  t2.stadium_id GROUP BY t2.stadium_id ORDER BY count(*) DESC LIMIT 1
```

## 48. train-cd5a4b149c36067c

Source: mp3_sql/data/train_memory.jsonl line 48

Find the number and time of the train that goes from Chennai to Guruvayur.

Structural comparison: JOIN: 2 -> 0; Aggregates: ['COUNT'] -> []

Draft:
```sql
SELECT COUNT(*) AS number_of_trains, train.time AS time
FROM train
JOIN route ON train.train_id = route.train_id
JOIN station ON route.station_id = station.id
WHERE station.network_name = 'Chennai' AND station.destination = 'Guruvayur';
```

Reference:
```sql
SELECT train_number ,  TIME FROM train WHERE origin  =  'Chennai' AND destination  =  'Guruvayur'
```

## 49. train-20210ade279627d0

Source: mp3_sql/data/train_memory.jsonl line 49

Find the distinct last names of the students who have class president votes.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT DISTINCT LName
FROM Student
WHERE Student.StuID IN (
    SELECT StuID
    FROM Voting_record
    WHERE Election_Cycle = 'Class' AND Class_President_Vote = 1
);
```

Reference:
```sql
SELECT DISTINCT T1.LName FROM STUDENT AS T1 JOIN VOTING_RECORD AS T2 ON T1.StuID  =  T2.CLASS_President_VOTE
```

## 50. train-29fa54fd35a2358f

Source: mp3_sql/data/train_memory.jsonl line 50

In which season and which stadium did any player have an injury of 'Foot injury' or 'Knee problem'?

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT game.Season, stadium.id
FROM game
JOIN injury_accident ON game.id = injury_accident.game_id
WHERE injury_accident.Injury IN ('Foot injury', 'Knee problem');
```

Reference:
```sql
SELECT T1.season ,  T2.name FROM game AS T1 JOIN stadium AS T2 ON T1.stadium_id  =  T2.id JOIN injury_accident AS T3 ON T1.id  =  T3.game_id WHERE T3.injury  =  'Foot injury' OR T3.injury  =  'Knee problem'
```

## 51. train-d6153d98a3bee081

Source: mp3_sql/data/train_memory.jsonl line 51

List the names of 5 users followed by the largest number of other users.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name, followers
FROM user_profiles
ORDER BY followers DESC
LIMIT 5;
```

Reference:
```sql
SELECT name FROM user_profiles ORDER BY followers DESC LIMIT 5
```

## 52. train-b58a7fb90b678870

Source: mp3_sql/data/train_memory.jsonl line 52

Find the number of employees whose title is IT Staff from each city?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT employees.city, COUNT(employees.id) AS count
FROM employees
GROUP BY employees.city;
```

Reference:
```sql
SELECT count(*) ,  city FROM employees WHERE title  =  'IT Staff' GROUP BY city
```

## 53. train-c350382a9d291bea

Source: mp3_sql/data/train_memory.jsonl line 53

What are the carriers of devices that are in stock in more than a single shop?

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Negation: 1 -> 0; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT device.Carrier
FROM device
JOIN stock ON device.Device_ID = stock.Device_ID
WHERE stock.Quantity > 1 AND device.Carrier IS NOT NULL;
```

Reference:
```sql
SELECT T2.Carrier FROM stock AS T1 JOIN device AS T2 ON T1.Device_ID  =  T2.Device_ID GROUP BY T1.Device_ID HAVING COUNT(*)  >  1
```

## 54. train-7fead106d06474e6

Source: mp3_sql/data/train_memory.jsonl line 54

Show all the buildings along with the number of faculty members the buildings have.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Building, COUNT(*) AS FacultyCount
FROM Faculty
JOIN Faculty_Participates_in ON Faculty.FacID = Faculty_Participates_in.FacID
GROUP BY Building;
```

Reference:
```sql
SELECT building ,  count(*) FROM Faculty GROUP BY building
```

## 55. train-e18b4cb2781bcef7

Source: mp3_sql/data/train_memory.jsonl line 55

What is the status code, mobile phone number and email address of customer with last name as Kohler or first name as Marina?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Customers.customer_status_code, Customers.email_address, Customers.phone_number
FROM Customers
WHERE Customers.last_name = 'Kohler' OR Customers.first_name = 'Marina';
```

Reference:
```sql
SELECT customer_status_code ,  cell_mobile_phone_number ,  email_address FROM Customers WHERE first_name = "Marina" OR last_name  =  "Kohler"
```

## 56. train-98ee35c92cdf8888

Source: mp3_sql/data/train_memory.jsonl line 56

What are the ids of stations that are located in San Francisco and have average bike availability above 10.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Set operations: 0 -> 1; Aggregates: [] -> ['avg']

Draft:
```sql
SELECT station.id
FROM station
WHERE city = 'San Francisco'
  AND status.station_id IN (
    SELECT station_id
    FROM status
    WHERE bikes_available > 10
  );
```

Reference:
```sql
SELECT id FROM station WHERE city  =  "San Francisco" INTERSECT SELECT station_id FROM status GROUP BY station_id HAVING avg(bikes_available)  >  10
```

## 57. train-cd9e58b04db398ad

Source: mp3_sql/data/train_memory.jsonl line 57

Find the name all districts with city area greater than 10 or population larger than 100000

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT district.District_name
FROM district
WHERE district.City_Area > 10 OR district.City_Population > 100000;
```

Reference:
```sql
SELECT district_name FROM district WHERE city_area  >  10 OR City_Population  >  100000
```

## 58. train-234846d0a52131c1

Source: mp3_sql/data/train_memory.jsonl line 58

List all employees in the circulation history of the document with id 1. List the employee's name.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Employees.employee_name
FROM Employees
JOIN circulation_history ON Employees.employee_id = circulation_history.employee_id
JOIN Document_Drafts ON circulation_history.document_id = Document_Drafts.document_id
WHERE Document_Drafts.draft_number = 1;
```

Reference:
```sql
SELECT Employees.employee_name FROM Employees JOIN Circulation_History ON Circulation_History.employee_id = Employees.employee_id WHERE Circulation_History.document_id = 1;
```

## 59. train-c1a0353ebad08379

Source: mp3_sql/data/train_memory.jsonl line 59

what are the event details of the services that have the type code 'Marriage'?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Event_Details
FROM Events
JOIN Services ON Events.Service_ID = Services.Service_ID
WHERE Service_Type_Code = 'Marriage';
```

Reference:
```sql
SELECT T1.event_details FROM EVENTS AS T1 JOIN Services AS T2 ON T1.Service_ID  =  T2.Service_ID WHERE T2.Service_Type_Code  =  'Marriage'
```

## 60. train-a1e00812edad6abe

Source: mp3_sql/data/train_memory.jsonl line 60

What are all the locations with a cinema?

Structural comparison: JOIN: 1 -> 0; GROUP BY: 1 -> 0; HAVING: 1 -> 0; DISTINCT: 0 -> 1; Aggregates: ['COUNT'] -> []

Draft:
```sql
SELECT cinema.Location
FROM cinema
WHERE cinema.Cinema_ID IN (
    SELECT cinema.Cinema_ID
    FROM schedule
    JOIN cinema ON schedule.Cinema_ID = cinema.Cinema_ID
    GROUP BY cinema.Cinema_ID
    HAVING COUNT(schedule.Film_ID) > 0
);
```

Reference:
```sql
SELECT DISTINCT LOCATION FROM cinema
```

## 61. train-4ff72d4ea9363a0b

Source: mp3_sql/data/train_memory.jsonl line 61

Find the claim id and claim date of the claim that incurred the most settlement count. Also tell me the count.

Structural comparison: Aggregates: ['COUNT'] -> ['count', 'count']

Draft:
```sql
SELECT Claims.Claim_ID, Claims.Date_Claim_Made, COUNT(Payments.Settlement_ID) AS settlement_count
FROM Claims
JOIN Payments ON Claims.Claim_ID = Payments.Settlement_ID
GROUP BY Claims.Claim_ID, Claims.Date_Claim_Made
ORDER BY settlement_count DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.claim_id ,  T1.date_claim_made ,  count(*) FROM Claims AS T1 JOIN Settlements AS T2 ON T1.claim_id  =  T2.claim_id GROUP BY T1.claim_id ORDER BY count(*) DESC LIMIT 1
```

## 62. train-2081b7a69433b079

Source: mp3_sql/data/train_memory.jsonl line 62

how many female dependents are there?

Structural comparison: DISTINCT: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT E.Essn) AS female_dependents
FROM dependent E
WHERE E.Sex = 'F';
```

Reference:
```sql
SELECT count(*) FROM dependent WHERE sex  =  'F'
```

## 63. train-e1a3cb58913853f7

Source: mp3_sql/data/train_memory.jsonl line 63

Return the investors who have invested in two or more entrepreneurs.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Investor
FROM entrepreneur
WHERE People_ID IN (
    SELECT People_ID
    FROM people
    GROUP BY People_ID
    HAVING COUNT(Entrepreneur_ID) > 1
)
```

Reference:
```sql
SELECT Investor FROM entrepreneur GROUP BY Investor HAVING COUNT(*)  >=  2
```

## 64. train-a68cce7600203868

Source: mp3_sql/data/train_memory.jsonl line 64

What are the names, checking balances, and savings balances of customers, ordered by the total of checking and savings balances descending?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name, checking.balance, savings.balance
FROM ACCOUNTS
JOIN SAVINGS ON ACCOUNTS.custid = SAVINGS.custid
JOIN CHECKING ON ACCOUNTS.custid = CHECKING.custid
ORDER BY checking.balance + savings.balance DESC;
```

Reference:
```sql
SELECT T2.balance ,  T3.balance ,  T1.name FROM accounts AS T1 JOIN checking AS T2 ON T1.custid  =  T2.custid JOIN savings AS T3 ON T1.custid  =  T3.custid ORDER BY T2.balance + T3.balance DESC
```

## 65. train-39b3bfcaec9f5317

Source: mp3_sql/data/train_memory.jsonl line 65

Find all the catalog publishers whose name contains "Murray"

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Catalogs.catalog_publisher
FROM Catalogs
WHERE Catalogs.catalog_publisher LIKE '%Murray%';
```

Reference:
```sql
SELECT distinct(catalog_publisher) FROM catalogs WHERE catalog_publisher LIKE "%Murray%"
```

## 66. train-89786c158337351e

Source: mp3_sql/data/train_memory.jsonl line 66

Find the id of the item whose title is "orange".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT i_id FROM item WHERE title = 'orange';
```

Reference:
```sql
SELECT i_id FROM item WHERE title  =  "orange"
```

## 67. train-31fe8ebdf0d79280

Source: mp3_sql/data/train_memory.jsonl line 67

How many models do not have the wifi function?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) 
FROM phone
WHERE WiFi = 'No';
```

Reference:
```sql
SELECT count(*) FROM chip_model WHERE wifi  =  'No'
```

## 68. train-2c04303e87927e53

Source: mp3_sql/data/train_memory.jsonl line 68

What are the unique ids of those departments where any manager is managing 4 or more employees.

Structural comparison: JOIN: 2 -> 0; DISTINCT: 0 -> 1

Draft:
```sql
SELECT departments.DEPARTMENT_ID
FROM departments
WHERE departments.DEPARTMENT_ID IN (
    SELECT DEPARTMENT_ID
    FROM employees
    JOIN job_history ON employees.EMPLOYEE_ID = job_history.EMPLOYEE_ID
    JOIN departments ON job_history.DEPARTMENT_ID = departments.DEPARTMENT_ID
    GROUP BY departments.DEPARTMENT_ID
    HAVING COUNT(employees.EMPLOYEE_ID) > 4
);
```

Reference:
```sql
SELECT DISTINCT department_id FROM employees GROUP BY department_id ,  manager_id HAVING COUNT(employee_id)  >= 4
```

## 69. train-fce0eb1609320133

Source: mp3_sql/data/train_memory.jsonl line 69

What is the effective date of the claim that has the largest amount of total settlement?

Structural comparison: JOIN: 4 -> 1; GROUP BY: 0 -> 1; Negation: 3 -> 0; Aggregates: ['MAX'] -> ['sum']

Draft:
```sql
SELECT Claims.Effective_Date
FROM Claims
JOIN Customers_Policies ON Claims.Claim_ID = Customers_Policies.Claim_ID
JOIN Available_Policies ON Customers_Policies.Policy_ID = Available_Policies.Policy_ID
JOIN Customers ON Customers_Policies.Customer_ID = Customers.Customer_ID
JOIN First_Notification_of_Loss ON Customers_Policies.Policy_ID = First_Notification_of_Loss.Policy_ID
WHERE Claims.Claim_ID IS NOT NULL
  AND Claims.Effective_Date IS NOT NULL
  AND Claims.Settlement_Amount IS NOT NULL
  AND Claims.Effective_Date > (SELECT MAX(Effective_Date) FROM Settlements)
ORDER BY Claims.Settlement_Amount DESC
LIMIT 1;
```

Reference:
```sql
SELECT t1.Effective_Date FROM claims AS t1 JOIN settlements AS t2 ON t1.claim_id  =  t2.claim_id GROUP BY t1.claim_id ORDER BY sum(t2.settlement_amount) DESC LIMIT 1
```

## 70. train-d15a8f3767669a61

Source: mp3_sql/data/train_memory.jsonl line 70

Show the ids of the employees who don't authorize destruction for any document.

Structural comparison: Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Employees.Employee_ID
FROM Employees
WHERE Employees.Employee_ID NOT IN (
    SELECT Document_ID
    FROM Documents_to_be_Destroyed
    WHERE Actual_Destruction_Date IS NULL OR Planned_Destruction_Date IS NULL
);
```

Reference:
```sql
SELECT employee_id FROM Employees EXCEPT SELECT Destruction_Authorised_by_Employee_ID FROM Documents_to_be_destroyed
```

## 71. train-013eec3892c82633

Source: mp3_sql/data/train_memory.jsonl line 71

Sort all the distinct product names in alphabetical order.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT product_name
FROM Products
ORDER BY product_name ASC;
```

Reference:
```sql
SELECT DISTINCT product_name FROM product ORDER BY product_name
```

## 72. train-3e675bf5deb5aee9

Source: mp3_sql/data/train_memory.jsonl line 72

Of complaints with the type code "Product Failure", how many had each different status code?

Structural comparison: JOIN: 3 -> 0; GROUP BY: 0 -> 1

Draft:
```sql
SELECT complaint_status_code, COUNT(*) AS count
FROM Complaints
JOIN Products ON Complaints.product_id = Products.product_id
JOIN Customers ON Complaints.customer_id = Customers.customer_id
JOIN Staff ON Complaints.staff_id = Staff.staff_id
WHERE complaint_type_code = 'Product Failure';
```

Reference:
```sql
SELECT complaint_status_code ,  count(*) FROM complaints WHERE complaint_type_code  =  "Product Failure" GROUP BY complaint_status_code
```

## 73. train-069336f0e8c52eef

Source: mp3_sql/data/train_memory.jsonl line 73

Find the number of projects which each scientist is working on and scientist's name.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Scientists.Name, COUNT(Projects.Code) AS ProjectCount
FROM AssignedTo
JOIN Projects ON AssignedTo.Project = Projects.Code
JOIN Scientists ON AssignedTo.Scientist = Scientists.SSN
GROUP BY Scientists.Name;
```

Reference:
```sql
SELECT count(*) ,  T1.name FROM scientists AS T1 JOIN assignedto AS T2 ON T1.ssn  =  T2.scientist GROUP BY T1.name
```

## 74. train-a5a3ceac14b25862

Source: mp3_sql/data/train_memory.jsonl line 74

What is the average number of attendees for performances?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(Num_of_Pieces) AS average_attendees
FROM member_attendance;
```

Reference:
```sql
SELECT avg(Attendance) FROM performance
```

## 75. train-80fe435824d2c3df

Source: mp3_sql/data/train_memory.jsonl line 75

Find all the female members of club "Bootup Baltimore". Show the first name and last name.

Structural comparison: JOIN: 0 -> 2

Draft:
```sql
SELECT LName, Fname
FROM Student
WHERE Sex = 'F' AND ClubID = (SELECT ClubID FROM Club WHERE ClubName = 'Bootup Baltimore');
```

Reference:
```sql
SELECT t3.fname ,  t3.lname FROM club AS t1 JOIN member_of_club AS t2 ON t1.clubid  =  t2.clubid JOIN student AS t3 ON t2.stuid  =  t3.stuid WHERE t1.clubname  =  "Bootup Baltimore" AND t3.sex  =  "F"
```

## 76. train-855a9ae761763180

Source: mp3_sql/data/train_memory.jsonl line 76

What are the names of photos taken with the lens brand 'Sigma' or 'Olympus'?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT photos.name
FROM photos
JOIN camera_lens ON photos.camera_lens_id = camera_lens.id
WHERE camera_lens.brand IN ('Sigma', 'Olympus');
```

Reference:
```sql
SELECT T1.name FROM camera_lens AS T1 JOIN photos AS T2 ON T2.camera_lens_id  =  T1.id WHERE T1.brand  =  'Sigma' OR T1.brand  =  'Olympus'
```

## 77. train-3e422a58e233bf0a

Source: mp3_sql/data/train_memory.jsonl line 77

which course has most number of registered students?

Structural comparison: LIMIT: 0 -> 1

Draft:
```sql
SELECT Courses.course_name, COUNT(Student_Course_Attendance.student_id) AS num_registered_students
FROM Courses
JOIN Student_Course_Attendance ON Courses.course_id = Student_Course_Attendance.course_id
GROUP BY Courses.course_name
ORDER BY num_registered_students DESC;
```

Reference:
```sql
SELECT T1.course_name FROM courses AS T1 JOIN student_course_registrations AS T2 ON T1.course_id = T2.course_Id GROUP BY T1.course_id ORDER BY count(*) DESC LIMIT 1
```

## 78. train-70a0e0b82325ccaa

Source: mp3_sql/data/train_memory.jsonl line 78

Show home city where at least two drivers older than 40 are from.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Negation: 1 -> 0; Aggregates: [] -> ['count']

Draft:
```sql
SELECT school.Home_city
FROM school
JOIN driver ON school.School_ID = driver.Driver_ID
WHERE driver.Age > 40 AND school.Home_city IS NOT NULL;
```

Reference:
```sql
SELECT home_city FROM driver WHERE age  >  40 GROUP BY home_city HAVING count(*)  >=  2
```

## 79. train-a03fa3547fb2d02e

Source: mp3_sql/data/train_memory.jsonl line 79

How many heads of the departments are older than 56 ?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) 
FROM head
WHERE age > 56;
```

Reference:
```sql
SELECT count(*) FROM head WHERE age  >  56
```

## 80. train-2bb4132d5573f186

Source: mp3_sql/data/train_memory.jsonl line 80

What are the names and seatings for all tracks opened after 2000, ordered by seating?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT race.Name, race.Seating
FROM race
JOIN track ON race.Race_ID = track.Track_ID
WHERE race.Date >= '2000-01-01'
ORDER BY race.Seating;
```

Reference:
```sql
SELECT name ,  seating FROM track WHERE year_opened  >  2000 ORDER BY seating
```

## 81. train-9d668beaa0b933fa

Source: mp3_sql/data/train_memory.jsonl line 81

What is the name of the technician whose team is not 'NYY'?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name
FROM technician
WHERE Team != 'NYY';
```

Reference:
```sql
SELECT Name FROM technician WHERE Team != "NYY"
```

## 82. train-3c3cdc38fa78ed03

Source: mp3_sql/data/train_memory.jsonl line 82

Find the names of reviewers who had given higher than 3 star ratings.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT name
FROM Reviewer
WHERE stars > 3;
```

Reference:
```sql
SELECT T2.name FROM Rating AS T1 JOIN Reviewer AS T2 ON T1.rID  =  T2.rID WHERE T1.stars  >  3
```

## 83. train-7f835a79aaf6ce93

Source: mp3_sql/data/train_memory.jsonl line 83

What are the characters of actors in descending order of age?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Character, age
FROM actor
ORDER BY age DESC;
```

Reference:
```sql
SELECT Character FROM actor ORDER BY age DESC
```

## 84. train-25a0b7cfb4c1ee95

Source: mp3_sql/data/train_memory.jsonl line 84

What are the different pilot names who had piloted a flight in the country 'United States' or in the airport named 'Billund Airport'?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT f.Pilot
FROM flight f
JOIN airport a ON f.airport_id = a.id
WHERE a.Country = 'United States' OR a.name = 'Billund Airport';
```

Reference:
```sql
SELECT DISTINCT T2.pilot FROM airport AS T1 JOIN flight AS T2 ON T1.id  =  T2.airport_id WHERE T1.country  =  'United States' OR T1.name  =  'Billund Airport'
```

## 85. train-0463e235c5abe7e8

Source: mp3_sql/data/train_memory.jsonl line 85

What is the number of ships?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS Number_of_ships FROM mission;
```

Reference:
```sql
SELECT count(*) FROM ship
```

## 86. train-46f94cd164fe4530

Source: mp3_sql/data/train_memory.jsonl line 86

Show the names of products that are in at least two events in ascending alphabetical order of product name.

Structural comparison: JOIN: 10 -> 1; GROUP BY: 8 -> 1; HAVING: 8 -> 1; ORDER BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Product_Name
FROM Products_in_Events
WHERE Event_ID IN (
    SELECT Event_ID
    FROM Events
    JOIN Parties_in_Events ON Events.Event_ID = Parties_in_Events.Event_ID
    JOIN Parties ON Parties.Party_ID = Parties_in_Events.Party_ID
    GROUP BY Event_ID
    HAVING Event_ID IN (
        SELECT Event_ID
        FROM Events
        JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
        GROUP BY Event_ID
        HAVING Event_ID IN (
            SELECT Event_ID
            FROM Events
            JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
            GROUP BY Event_ID
            HAVING Event_ID IN (
                SELECT Event_ID
                FROM Events
                JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                GROUP BY Event_ID
                HAVING Event_ID IN (
                    SELECT Event_ID
                    FROM Events
                    JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                    GROUP BY Event_ID
                    HAVING Event_ID IN (
                        SELECT Event_ID
                        FROM Events
                        JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                        GROUP BY Event_ID
                        HAVING Event_ID IN (
                            SELECT Event_ID
                            FROM Events
                            JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                            GROUP BY Event_ID
                            HAVING Event_ID IN (
                                SELECT Event_ID
                                FROM Events
                                JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                                GROUP BY Event_ID
                                HAVING Event_ID IN (
                                    SELECT Event_ID
                                    FROM Events
                                    JOIN Products_in_Events ON Events.Event_ID = Products_in_Events.Event_ID
                                    GROUP
```

Reference:
```sql
SELECT T1.Product_Name FROM Products AS T1 JOIN Products_in_Events AS T2 ON T1.Product_ID  =  T2.Product_ID GROUP BY T1.Product_Name HAVING COUNT(*)  >=  2 ORDER BY T1.Product_Name
```

## 87. train-abb26e6a5c694633

Source: mp3_sql/data/train_memory.jsonl line 87

What is each customer's move in date, and the corresponding customer id and details?

Structural comparison: JOIN: 3 -> 1

Draft:
```sql
SELECT Customers.customer_id, Customers.customer_details
FROM Customers
JOIN Customer_Event_Notes ON Customers.customer_id = Customer_Event_Notes.customer_id
JOIN Customer_Events ON Customer_Event_Notes.customer_event_id = Customer_Events.customer_event_id
JOIN Customers ON Customer_Events.customer_id = Customers.customer_id;
```

Reference:
```sql
SELECT T2.date_moved_in ,  T1.customer_id ,  T1.customer_details FROM Customers AS T1 JOIN Customer_Events AS T2 ON T1.customer_id  =  T2.customer_id
```

## 88. train-605f52af5a5941d3

Source: mp3_sql/data/train_memory.jsonl line 88

What are the names of studios that have produced films with both Nicholas Meyer and Walter Hill?

Structural comparison: JOIN: 10 -> 0; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT film.Film_ID, film.Title, film.Studio
FROM film
JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
WHERE film.Studio IS NOT NULL AND film.Film_ID IN (
    SELECT Film_ID
    FROM film
    JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
    WHERE film.Film_ID IN (
        SELECT Film_ID
        FROM film
        JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
        WHERE film.Film_ID IN (
            SELECT Film_ID
            FROM film
            JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
            WHERE film.Film_ID IN (
                SELECT Film_ID
                FROM film
                JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                WHERE film.Film_ID IN (
                    SELECT Film_ID
                    FROM film
                    JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                    WHERE film.Film_ID IN (
                        SELECT Film_ID
                        FROM film
                        JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                        WHERE film.Film_ID IN (
                            SELECT Film_ID
                            FROM film
                            JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                            WHERE film.Film_ID IN (
                                SELECT Film_ID
                                FROM film
                                JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                                WHERE film.Film_ID IN (
                                    SELECT Film_ID
                                    FROM film
                                    JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
                                    WHERE film.Film_ID IN
```

Reference:
```sql
SELECT Studio FROM film WHERE Director  =  "Nicholas Meyer" INTERSECT SELECT Studio FROM film WHERE Director  =  "Walter Hill"
```

## 89. train-b418b7d36a8f6e72

Source: mp3_sql/data/train_memory.jsonl line 89

Give the distinct names of wines made before 2000 or after 2010.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT wine.Name
FROM wine
WHERE wine.Year < 2000 OR wine.Year > 2010;
```

Reference:
```sql
SELECT DISTINCT Name FROM WINE WHERE YEAR  <  2000 OR YEAR  >  2010
```

## 90. train-595cd42f4d82274d

Source: mp3_sql/data/train_memory.jsonl line 90

What are the names and locations of all enzymes listed?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT enzyme.name, enzyme.Location
FROM enzyme;
```

Reference:
```sql
SELECT name ,  LOCATION FROM enzyme
```

## 91. train-3be8156fa7feff19

Source: mp3_sql/data/train_memory.jsonl line 91

Return the average enrollment of universities founded before 1850.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(university.Enrollment)
FROM university
WHERE Founded < 1850;
```

Reference:
```sql
SELECT avg(enrollment) FROM university WHERE founded  <  1850
```

## 92. train-e6e062d18cbdface

Source: mp3_sql/data/train_memory.jsonl line 92

What are the names of teams that do no have match season record?

Structural comparison: Negation: 0 -> 1

Draft:
```sql
SELECT Team.Name
FROM match_season
WHERE Season IS NULL OR Draft_Pick_Number IS NULL OR Draft_Class IS NULL OR Team IS NULL;
```

Reference:
```sql
SELECT Name FROM team WHERE Team_id NOT IN (SELECT Team FROM match_season)
```

## 93. train-1a1ca6ce36878e21

Source: mp3_sql/data/train_memory.jsonl line 93

What are the name and the nationality of the host of the highest age?

Structural comparison: JOIN: 1 -> 0; GROUP BY: 1 -> 0; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT host.Name, host.Nationality
FROM host
WHERE host.Age = (
    SELECT MAX(host.Age)
    FROM host
) AND host.Host_ID IN (
    SELECT host.Host_ID
    FROM host
    JOIN party_host ON host.Host_ID = party_host.Host_ID
    GROUP BY host.Host_ID
    ORDER BY party_host.Is_Main_in_Charge = TRUE
    LIMIT 1
);
```

Reference:
```sql
SELECT Name ,  Nationality FROM HOST ORDER BY Age DESC LIMIT 1
```

## 94. train-bd4d76f20cc02238

Source: mp3_sql/data/train_memory.jsonl line 94

How many papers are written by authors from the institution "University of Pennsylvania"?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT COUNT(paperID) FROM Papers WHERE paperID IN (
    SELECT paperID
    FROM Authorship
    JOIN Authors ON Authorship.authID = Authors.authID
    JOIN Inst ON Authorship.instID = Inst.instID
    WHERE Inst.name = 'University of Pennsylvania'
);
```

Reference:
```sql
SELECT count(DISTINCT t1.title) FROM papers AS t1 JOIN authorship AS t2 ON t1.paperid  =  t2.paperid JOIN inst AS t3 ON t2.instid  =  t3.instid WHERE t3.name  =  "University of Pennsylvania"
```

## 95. train-c69409298c1babeb

Source: mp3_sql/data/train_memory.jsonl line 95

Find the stories of the building with the largest height.

Structural comparison: JOIN: 2 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT Building.Stories
FROM Companies
JOIN Office_locations ON Companies.id = Office_locations.company_id
JOIN buildings ON Office_locations.building_id = buildings.id
WHERE buildings.Height = (SELECT MAX(buildings.Height) FROM buildings);
```

Reference:
```sql
SELECT Stories FROM buildings ORDER BY Height DESC LIMIT 1
```

## 96. train-44606809b59719b2

Source: mp3_sql/data/train_memory.jsonl line 96

What are the ids of all students who live in CHI?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT StuID
FROM Student
WHERE city_code = 'CHI';
```

Reference:
```sql
SELECT StuID FROM Student WHERE city_code  =  "CHI"
```

## 97. train-edf47d8c53caa4a6

Source: mp3_sql/data/train_memory.jsonl line 97

Show the authors who have submissions to more than one workshop.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT submission.Author
FROM submission
JOIN acceptance ON submission.Submission_ID = acceptance.Submission_ID
GROUP BY submission.Author
HAVING COUNT(acceptance.Workshop_ID) > 1;
```

Reference:
```sql
SELECT T2.Author FROM acceptance AS T1 JOIN submission AS T2 ON T1.Submission_ID  =  T2.Submission_ID GROUP BY T2.Author HAVING COUNT(DISTINCT T1.workshop_id)  >  1
```

## 98. train-c2751e1b0f8445f3

Source: mp3_sql/data/train_memory.jsonl line 98

Which allergy type is most common?

Structural comparison: Aggregates: [] -> ['count']

Draft:
```sql
SELECT AllergyType FROM Has_Allergy GROUP BY AllergyType ORDER BY AllergyType DESC LIMIT 1;
```

Reference:
```sql
SELECT allergytype FROM Allergy_type GROUP BY allergytype ORDER BY count(*) DESC LIMIT 1
```

## 99. train-9298504d6637432f

Source: mp3_sql/data/train_memory.jsonl line 99

Please show the most common publication date.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Publication_Date
FROM publication
WHERE Book_ID = (
    SELECT Book_ID
    FROM book
    ORDER BY Issues DESC
    LIMIT 1
);
```

Reference:
```sql
SELECT Publication_Date FROM publication GROUP BY Publication_Date ORDER BY COUNT(*) DESC LIMIT 1
```

## 100. train-14056f233609c04f

Source: mp3_sql/data/train_memory.jsonl line 100

Show the station name with greatest number of trains.

Structural comparison: GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> ['count']

Draft:
```sql
SELECT station.Name
FROM station
JOIN train ON station.Station_ID = train.Train_ID
WHERE train.Service = 'Main' AND station.Number_of_Platforms = (SELECT MAX(station.Number_of_Platforms) FROM station);
```

Reference:
```sql
SELECT T2.name FROM train_station AS T1 JOIN station AS T2 ON T1.station_id  =  T2.station_id GROUP BY T1.station_id ORDER BY count(*) DESC LIMIT 1
```

## 101. train-13c1ad33d770f706

Source: mp3_sql/data/train_memory.jsonl line 101

find the highest support percentage, lowest consider rate and oppose rate of all candidates.

Structural comparison: ORDER BY: 1 -> 0; LIMIT: 1 -> 0; Aggregates: [] -> ['max', 'min', 'min']

Draft:
```sql
SELECT Candidate_ID, Support_rate, Consider_rate, Oppose_rate, Unsure_rate
FROM candidate
ORDER BY Support_rate DESC, Consider_rate ASC, Oppose_rate ASC
LIMIT 1;
```

Reference:
```sql
SELECT max(support_rate) ,  min(consider_rate) ,  min(oppose_rate) FROM candidate
```

## 102. train-7460a2717af25b6a

Source: mp3_sql/data/train_memory.jsonl line 102

Show all distinct building descriptions.

Structural comparison: DISTINCT: 0 -> 1; ORDER BY: 1 -> 0; LIMIT: 1 -> 0

Draft:
```sql
SELECT building_full_name
FROM Apartment_Buildings
ORDER BY building_full_name
LIMIT 100;
```

Reference:
```sql
SELECT DISTINCT building_description FROM Apartment_Buildings
```

## 103. train-a92390b55ea9e8f0

Source: mp3_sql/data/train_memory.jsonl line 103

Which destination has least number of flights?

Structural comparison: HAVING: 1 -> 0; LIMIT: 0 -> 1; Aggregates: ['COUNT', 'COUNT', 'COUNT'] -> ['count']

Draft:
```sql
SELECT destination, COUNT(*) AS num_flights
FROM flight
GROUP BY destination
HAVING COUNT(*) = (SELECT COUNT(*) FROM flight)
ORDER BY destination ASC;
```

Reference:
```sql
SELECT destination FROM Flight GROUP BY destination ORDER BY count(*) LIMIT 1
```

## 104. train-d656b09ec4cfd02f

Source: mp3_sql/data/train_memory.jsonl line 104

What is the number of airports per country, ordered from most to least?

Structural comparison: JOIN: 1 -> 0; Aggregates: ['COUNT'] -> ['count', 'count']

Draft:
```sql
SELECT country, COUNT(*) AS count
FROM airlines
JOIN airports ON airlines.alid = airports.alid
GROUP BY country
ORDER BY count DESC;
```

Reference:
```sql
SELECT count(*) ,  country FROM airports GROUP BY country ORDER BY count(*) DESC
```

## 105. train-8fd907d67d2b505f

Source: mp3_sql/data/train_memory.jsonl line 105

How many elections are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM election;
```

Reference:
```sql
SELECT count(*) FROM election
```

## 106. train-5862f321645a8c03

Source: mp3_sql/data/train_memory.jsonl line 106

For each phone, show its names and total number of stocks.

Structural comparison: JOIN: 2 -> 1; Aggregates: [] -> ['sum']

Draft:
```sql
SELECT Name, Num_of_stock
FROM phone
JOIN phone_market ON phone.Phone_ID = phone_market.Phone_ID
JOIN market ON phone_market.Market_ID = market.Market_ID
GROUP BY Name, Num_of_stock;
```

Reference:
```sql
SELECT T2.Name ,  sum(T1.Num_of_stock) FROM phone_market AS T1 JOIN phone AS T2 ON T1.Phone_ID  =  T2.Phone_ID GROUP BY T2.Name
```

## 107. train-cd9f1f2e76a43a5f

Source: mp3_sql/data/train_memory.jsonl line 107

Find the names of all instructors whose salary is greater than the salary of all instructors in the Biology department.

Structural comparison: Aggregates: [] -> ['max']

Draft:
```sql
SELECT i.name
FROM instructor i
WHERE i.salary > (SELECT salary FROM instructor WHERE i.dept_name = 'Biology');
```

Reference:
```sql
SELECT name FROM instructor WHERE salary  >  (SELECT max(salary) FROM instructor WHERE dept_name  =  'Biology')
```

## 108. train-87ebece5bcb602cb

Source: mp3_sql/data/train_memory.jsonl line 108

How many budget types do we have?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM Ref_Budget_Codes;
```

Reference:
```sql
SELECT count(*) FROM Ref_budget_codes
```

## 109. train-10ac6a0d4abde268

Source: mp3_sql/data/train_memory.jsonl line 109

Which film has the most number of actors or actresses? List the film name, film id and description.

Structural comparison: JOIN: 2 -> 1; LIMIT: 0 -> 1

Draft:
```sql
SELECT film.title, film.film_id, film.description
FROM film
JOIN film_actor ON film.film_id = film_actor.film_id
JOIN film_category ON film.film_id = film_category.film_id
GROUP BY film.title, film.film_id, film.description
ORDER BY COUNT(film_actor.actor_id) DESC;
```

Reference:
```sql
SELECT T2.title ,  T2.film_id ,  T2.description FROM film_actor AS T1 JOIN film AS T2 ON T1.film_id  =  T2.film_id GROUP BY T2.film_id ORDER BY count(*) DESC LIMIT 1
```

## 110. train-e384f9615914cc71

Source: mp3_sql/data/train_memory.jsonl line 110

Which physicians are trained in procedures that are more expensive than 5000?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Physician.Name
FROM Physician
JOIN Prescribes ON Physician.EmployeeID = Prescribes.Physician
JOIN Procedures ON Prescribes.Patient = Procedures.Code
WHERE Procedures.Cost > 5000;
```

Reference:
```sql
SELECT T1.name FROM physician AS T1 JOIN trained_in AS T2 ON T1.employeeid  =  T2.physician JOIN procedures AS T3 ON T3.code  =  T2.treatment WHERE T3.cost  >  5000
```

## 111. train-3875922144161242

Source: mp3_sql/data/train_memory.jsonl line 111

What are the price ranges of hotels?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT price_range FROM Hotels;
```

Reference:
```sql
SELECT price_range FROM HOTELS
```

## 112. train-d677270382049598

Source: mp3_sql/data/train_memory.jsonl line 112

How many states that have some college students playing in the mid position but not in the goalie position.

Structural comparison: JOIN: 1 -> 2; DISTINCT: 1 -> 0; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT College.state) AS state_count
FROM College
JOIN Tryout ON College.cName = Tryout.cName
WHERE Tryout.pPos = 'Mid' AND Tryout.pPos != 'Goalie';
```

Reference:
```sql
SELECT COUNT(*) FROM (SELECT T1.state FROM college AS T1 JOIN tryout AS T2 ON T1.cName  =  T2.cName WHERE T2.pPos  =  'mid' EXCEPT SELECT T1.state FROM college AS T1 JOIN tryout AS T2 ON T1.cName  =  T2.cName WHERE T2.pPos  =  'goalie')
```

## 113. train-9d3553bf282c2ec9

Source: mp3_sql/data/train_memory.jsonl line 113

How many classes exist for each school?

Structural comparison: JOIN: 3 -> 2

Draft:
```sql
SELECT 
    DEPT_CODE,
    COUNT(ENROLL.STU_NUM) AS number_of_classes_per_school
FROM 
    COURSE
JOIN 
    ENROLL ON COURSE.CRS_CODE = ENROLL.CLASS_CODE
JOIN 
    STUDENT ON ENROLL.STU_NUM = STUDENT.STU_NUM
JOIN 
    DEPARTMENT ON STUDENT.DEPT_CODE = DEPARTMENT.DEPT_CODE
GROUP BY 
    DEPT_CODE;
```

Reference:
```sql
SELECT count(*) ,  T3.school_code FROM CLASS AS T1 JOIN course AS T2 ON T1.crs_code  =  T2.crs_code JOIN department AS T3 ON T2.dept_code  =  T3.dept_code GROUP BY T3.school_code
```

## 114. train-def599847f336c5c

Source: mp3_sql/data/train_memory.jsonl line 114

What is the name of the room that can accommodate the most people?

Structural comparison: JOIN: 1 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1

Draft:
```sql
SELECT Rooms.roomName
FROM Reservations
JOIN Rooms ON Reservations.Room = Rooms.RoomId
WHERE Reservations.Adults + Reservations.Kids > Rooms.maxOccupancy;
```

Reference:
```sql
SELECT roomName FROM Rooms ORDER BY maxOccupancy DESC LIMIT 1;
```

## 115. train-8d628eb7000f13b7

Source: mp3_sql/data/train_memory.jsonl line 115

What are the ids, types, and details of the organization with the most research staff?

Structural comparison: JOIN: 5 -> 1; LIMIT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Projects.project_id, Document_Types.document_type_code, Documents.other_details
FROM Projects
JOIN Document_Types ON Projects.organisation_id = Document_Types.document_type_code
JOIN Documents ON Projects.project_id = Documents.document_type_code
JOIN Research_Staff ON Projects.project_id = Research_Staff.project_id
JOIN Staff_Roles ON Research_Staff.staff_id = Staff_Roles.staff_id
JOIN Projects ON Projects.project_id = Research_Staff.project_id
WHERE Research_Staff.employer_organisation_id = Organisation_Types.organisation_type
GROUP BY Projects.project_id, Document_Types.document_type_code, Documents.other_details
ORDER BY Research_Staff.staff_id DESC;
```

Reference:
```sql
SELECT T1.organisation_id ,  T1.organisation_type ,  T1.organisation_details FROM Organisations AS T1 JOIN Research_Staff AS T2 ON T1.organisation_id  =  T2.employer_organisation_id GROUP BY T1.organisation_id ORDER BY count(*) DESC LIMIT 1
```

## 116. train-3a0472b52aeb6434

Source: mp3_sql/data/train_memory.jsonl line 116

What are the names and countries of members?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT member.Name, member.Country
FROM member;
```

Reference:
```sql
SELECT Name ,  Country FROM member
```

## 117. train-a467066980f67eb5

Source: mp3_sql/data/train_memory.jsonl line 117

What is the least common faculty rank?

Structural comparison: GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Faculty.FacID, Faculty.Rank
FROM Faculty
WHERE Faculty.Rank IN (
    SELECT Rank
    FROM Gradeconversion
    WHERE Gradeconversion.lettergrade = 'L'
);
```

Reference:
```sql
SELECT Rank FROM FACULTY GROUP BY Rank ORDER BY count(*) ASC LIMIT 1
```

## 118. train-8346752aee4d7d6b

Source: mp3_sql/data/train_memory.jsonl line 118

What are the case burdens of counties, ordered descending by population?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT County_ID, Population, Case_burden
FROM county_public_safety
ORDER BY Population DESC;
```

Reference:
```sql
SELECT Case_burden FROM county_public_safety ORDER BY Population DESC
```

## 119. train-2da5adeed09137f6

Source: mp3_sql/data/train_memory.jsonl line 119

Which teacher teaches the most students? Give me the first name and last name of the teacher.

Structural comparison: JOIN: 0 -> 1; GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT t.FirstName, t.LastName
FROM teachers t
ORDER BY Grade ASC
LIMIT 1;
```

Reference:
```sql
SELECT T2.firstname ,  T2.lastname FROM list AS T1 JOIN teachers AS T2 ON T1.classroom  =  T2.classroom GROUP BY T2.firstname ,  T2.lastname ORDER BY count(*) DESC LIMIT 1
```

## 120. train-645e7368f82140e1

Source: mp3_sql/data/train_memory.jsonl line 120

Show name, address road, and city for all branches sorted by open year.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT member.Name, branch.Address_road, branch.City
FROM member
JOIN branch ON member.Member_ID = branch.Member_ID
ORDER BY branch.Open_year;
```

Reference:
```sql
SELECT name ,  address_road ,  city FROM branch ORDER BY open_year
```

## 121. train-302990f3c1a7a3af

Source: mp3_sql/data/train_memory.jsonl line 121

Return the average and minimum ages across artists from the United States.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(artist.Age), MIN(artist.Age)
FROM artist
WHERE Country = 'United States';
```

Reference:
```sql
SELECT avg(age) ,  min(age) FROM artist WHERE country  =  'United States'
```

## 122. train-92127dd880edf096

Source: mp3_sql/data/train_memory.jsonl line 122

Count the number of characteristics of the product named 'laurel'.

Structural comparison: JOIN: 0 -> 2

Draft:
```sql
SELECT COUNT(*) AS count
FROM Products
WHERE product_name = 'laurel';
```

Reference:
```sql
SELECT count(*) FROM products AS t1 JOIN product_characteristics AS t2 ON t1.product_id  =  t2.product_id JOIN CHARACTERISTICS AS t3 ON t2.characteristic_id  =  t3.characteristic_id WHERE t1.product_name  =  "laurel"
```

## 123. train-fccba8a78ff46b21

Source: mp3_sql/data/train_memory.jsonl line 123

How many buildings are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM building;
```

Reference:
```sql
SELECT count(*) FROM building
```

## 124. train-01e6ced9ddce8088

Source: mp3_sql/data/train_memory.jsonl line 124

In which year did the most recent crime happen?

Structural comparison: ORDER BY: 1 -> 0; LIMIT: 1 -> 0; Aggregates: [] -> ['max']

Draft:
```sql
SELECT Year FROM perpetrator ORDER BY Year DESC LIMIT 1;
```

Reference:
```sql
SELECT max(YEAR) FROM perpetrator;
```

## 125. train-da468732a455b48c

Source: mp3_sql/data/train_memory.jsonl line 125

What is the average fee for a CSU campus in the year of 1996?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(CampusFee) FROM csu_fees WHERE Year = 1996;
```

Reference:
```sql
SELECT avg(campusfee) FROM csu_fees WHERE YEAR  =  1996
```

## 126. train-beed28872fa1c0a7

Source: mp3_sql/data/train_memory.jsonl line 126

How many main stream browsers whose market share is at least 5 exist?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) 
FROM browser
WHERE market_share >= 5;
```

Reference:
```sql
SELECT count(*) FROM browser WHERE market_share  >=  5
```

## 127. train-54d52066b7f487ee

Source: mp3_sql/data/train_memory.jsonl line 127

What are the names and arrival times of trains?

Structural comparison: JOIN: 3 -> 0

Draft:
```sql
SELECT train.Name, train.Arrival
FROM train
JOIN railway_manage ON train.Railway_ID = railway_manage.Railway_ID
JOIN railway ON railway.Railway_ID = railway_manage.Railway_ID
JOIN manager ON railway_manage.Manager_ID = manager.Manager_ID;
```

Reference:
```sql
SELECT Name ,  Arrival FROM train
```

## 128. train-124cfda5f578162f

Source: mp3_sql/data/train_memory.jsonl line 128

What are the details of the lots which are not used in any transactions?

Structural comparison: JOIN: 0 -> 1; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Lots.lot_details
FROM Lots
WHERE lot_id NOT IN (
    SELECT lot_id
    FROM Transactions
    WHERE transaction_type_code = 'unknown' OR transaction_type_code IS NULL
)
```

Reference:
```sql
SELECT lot_details FROM Lots EXCEPT SELECT T1.lot_details FROM Lots AS T1 JOIN transactions_lots AS T2 ON T1.lot_id  =  T2.lot_id
```

## 129. train-f10251d657268411

Source: mp3_sql/data/train_memory.jsonl line 129

Show all school names in alphabetical order.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT School_name
FROM School
ORDER BY School_name ASC;
```

Reference:
```sql
SELECT school_name FROM school ORDER BY school_name
```

## 130. train-1a0e46056c5223f7

Source: mp3_sql/data/train_memory.jsonl line 130

What is the average and maximum damage in millions for storms that had a max speed over 1000?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(Damage_millions_USD), MAX(Damage_millions_USD)
FROM storm
WHERE Max_speed > 1000;
```

Reference:
```sql
SELECT avg(damage_millions_USD) ,  max(damage_millions_USD) FROM storm WHERE max_speed  >  1000
```

## 131. train-f08c41fc949fa5bc

Source: mp3_sql/data/train_memory.jsonl line 131

What are the maximum and minimum week on top of all volumes?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT MAX(Volume.Wweeks_on_Top) AS max_weeks, MIN(Volume.Wweeks_on_Top) AS min_weeks
FROM volume V
JOIN artist ON V.Artist_ID = artist.Artist_ID
```

Reference:
```sql
SELECT max(Weeks_on_Top) ,  min(Weeks_on_Top) FROM volume
```

## 132. train-014b085c05cc56cc

Source: mp3_sql/data/train_memory.jsonl line 132

Show the product type codes which have at least two products.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Products.product_type_code
FROM Products
WHERE product_type_code IN (
    SELECT product_type_code
    FROM Customer_Orders
    JOIN Order_Items ON Customer_Orders.order_id = Order_Items.order_id
    GROUP BY Order_Items.order_id
    HAVING COUNT(Order_Items.order_id) >= 2
);
```

Reference:
```sql
SELECT product_type_code FROM products GROUP BY product_type_code HAVING count(*)  >=  2
```

## 133. train-b6fb576f42735a4b

Source: mp3_sql/data/train_memory.jsonl line 133

How many tracks belong to rock genre?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS total_tracks
FROM Track
WHERE GenreId IN (
    SELECT GenreId
    FROM Genre
    WHERE Name = 'rock'
);
```

Reference:
```sql
SELECT COUNT(*) FROM GENRE AS T1 JOIN TRACK AS T2 ON T1.GenreId  =  T2.GenreId WHERE T1.Name  =  "Rock"
```

## 134. train-a71a73dd665128c9

Source: mp3_sql/data/train_memory.jsonl line 134

Find all the stage positions of the musicians with first name "Solveig"

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Performance.StagePosition
FROM Performance
JOIN Band ON Performance.Bandmate = Band.Id
WHERE Band.Firstname = 'Solveig';
```

Reference:
```sql
SELECT DISTINCT T1.stageposition FROM Performance AS T1 JOIN Band AS T2 ON T1.bandmate  =  T2.id WHERE Firstname  =  "Solveig"
```

## 135. train-8ff5a3df8a7ef436

Source: mp3_sql/data/train_memory.jsonl line 135

What is the city with the smallest GDP? Return the city and its GDP.

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MIN'] -> []

Draft:
```sql
SELECT city.City, city.GDP
FROM city
WHERE city.GDP = (
    SELECT MIN(city.GDP)
    FROM city
);
```

Reference:
```sql
SELECT city ,  GDP FROM city ORDER BY GDP LIMIT 1
```

## 136. train-a99d30ffa165b095

Source: mp3_sql/data/train_memory.jsonl line 136

Find the name and age of all males in order of their age.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name, age
FROM Person
WHERE gender = 'Male'
ORDER BY age ASC;
```

Reference:
```sql
SELECT name FROM Person WHERE gender  =  'male' ORDER BY age
```

## 137. train-95a314f35afc0f75

Source: mp3_sql/data/train_memory.jsonl line 137

List the names of pilots in ascending order of rank.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT pilot.Pilot_name
FROM pilot
ORDER BY pilot.Rank ASC;
```

Reference:
```sql
SELECT Pilot_name FROM pilot ORDER BY Rank ASC
```

## 138. train-4f5b130901d31075

Source: mp3_sql/data/train_memory.jsonl line 138

How many types of products have Rodrick Heaney bought in total?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT address_type) AS product_types
FROM Customer_Orders
JOIN Customer_Addresses ON Customer_Orders.customer_id = Customer_Addresses.address_id
JOIN Customers ON Customer_Addresses.customer_id = Customers.customer_id
WHERE customer_name = 'Rodrick Heaney';
```

Reference:
```sql
SELECT count(DISTINCT t3.product_id) FROM customers AS t1 JOIN customer_orders AS t2 ON t1.customer_id  =  t2.customer_id JOIN order_items AS t3 ON t2.order_id  =  t3.order_id WHERE t1.customer_name  =  "Rodrick Heaney"
```

## 139. train-e19353a09ca35d7f

Source: mp3_sql/data/train_memory.jsonl line 139

List the names of players that do not have coaches.

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT player.Player_name
FROM player
WHERE player.Player_ID NOT IN (
    SELECT player.Player_ID
    FROM player_coach
    JOIN player ON player.Player_ID = player_coach.Player_ID
    JOIN coach ON player_coach.Coach_ID = coach.Coach_ID
    WHERE coach.Coach_ID IS NULL
);
```

Reference:
```sql
SELECT Player_name FROM player WHERE Player_ID NOT IN (SELECT Player_ID FROM player_coach)
```

## 140. train-45d66b4045acfcab

Source: mp3_sql/data/train_memory.jsonl line 140

What are the average and minimum age of captains in different class?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Class, AVG(age), MIN(age)
FROM captain
GROUP BY Class;
```

Reference:
```sql
SELECT avg(age) ,  min(age) ,  CLASS FROM captain GROUP BY CLASS
```

## 141. train-53244827712ed225

Source: mp3_sql/data/train_memory.jsonl line 141

What is the id and last name of the driver who participated in the most races after 2010?

Structural comparison: GROUP BY: 0 -> 1

Draft:
```sql
SELECT drivers.driverId, drivers.surname
FROM drivers
JOIN qualifying ON drivers.driverId = qualifying.driverId
JOIN races ON qualifying.raceId = races.raceId
WHERE races.year >= 2010
ORDER BY COUNT(races.raceId) DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.driverid ,  T1.surname FROM drivers AS T1 JOIN results AS T2 ON T1.driverid  =  T2.driverid JOIN races AS T3 ON T2.raceid = T3.raceid WHERE T3.year > 2010 GROUP BY T1.driverid ORDER BY count(*) DESC LIMIT 1
```

## 142. train-f12a83a54317b891

Source: mp3_sql/data/train_memory.jsonl line 142

List the height and weight of people in descending order of height.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT People_ID, Height, Weight
FROM people
ORDER BY Height DESC;
```

Reference:
```sql
SELECT Height ,  Weight FROM people ORDER BY Height DESC
```

## 143. train-2b14d66b7b30cb1d

Source: mp3_sql/data/train_memory.jsonl line 143

Show the names of journalists and the names of the events they reported in ascending order

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT journalist.Name, event.Name
FROM journalist
JOIN news_report ON journalist.journalist_ID = news_report.journalist_ID
JOIN event ON news_report.Event_ID = event.Event_ID
ORDER BY Name ASC;
```

Reference:
```sql
SELECT T3.Name ,  T2.Name FROM news_report AS T1 JOIN event AS T2 ON T1.Event_ID  =  T2.Event_ID JOIN journalist AS T3 ON T1.journalist_ID  =  T3.journalist_ID ORDER BY T2.Event_Attendance ASC
```

## 144. train-de00029c59189f9e

Source: mp3_sql/data/train_memory.jsonl line 144

What are the usernames and passwords of users that have the most common role?

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Users.user_name, Users.password
FROM Users
WHERE Users.role_code IN (
    SELECT role_code
    FROM Roles
    ORDER BY role_code
    LIMIT 1
)
```

Reference:
```sql
SELECT user_name ,  password FROM users GROUP BY role_code ORDER BY count(*) DESC LIMIT 1
```

## 145. train-8a4643fe5a0c3589

Source: mp3_sql/data/train_memory.jsonl line 145

Find the names of the customers who have order status both "On Road" and "Shipped".

Structural comparison: JOIN: 4 -> 2; Set operations: 0 -> 1

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
JOIN Orders ON Customers.customer_id = Orders.customer_id
JOIN Order_Items ON Orders.order_id = Order_Items.order_id
JOIN Invoices ON Order_Items.order_id = Invoices.invoice_number
JOIN Shipments ON Orders.order_id = Shipments.order_id
WHERE Order_Items.order_item_status = 'On Road' AND Order_Items.order_item_status = 'Shipped';
```

Reference:
```sql
SELECT T1.customer_name FROM customers AS T1 JOIN orders AS T2 ON T1.customer_id = T2.customer_id WHERE T2.order_status = "On Road" INTERSECT SELECT T1.customer_name FROM customers AS T1 JOIN orders AS T2 ON T1.customer_id = T2.customer_id WHERE T2.order_status = "Shipped"
```

## 146. train-fa68f39eff74905e

Source: mp3_sql/data/train_memory.jsonl line 146

What are the names and headquarters of all companies ordered by descending market value?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT company.Company, company.Headquarters
FROM company
ORDER BY company.Market_Value DESC;
```

Reference:
```sql
SELECT company ,  headquarters FROM company ORDER BY market_value DESC
```

## 147. train-f11f91817ee4e21f

Source: mp3_sql/data/train_memory.jsonl line 147

List the email addresses of the drama workshop groups located in Alaska state.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Clients.Customer_Email_Address
FROM Clients
JOIN Addresses ON Clients.Address_ID = Addresses.Address_ID
JOIN Drama_Workshop_Groups ON Addresses.Address_ID = Drama_Workshop_Groups.Address_ID
WHERE Drama_Workshop_Groups.State_County = 'Alaska';
```

Reference:
```sql
SELECT T2.Store_Email_Address FROM Addresses AS T1 JOIN Drama_Workshop_Groups AS T2 ON T1.Address_ID  =  T2.Address_ID WHERE T1.State_County  =  "Alaska"
```

## 148. train-51950b86af56b224

Source: mp3_sql/data/train_memory.jsonl line 148

Show the names of people, and dates and venues of debates they are on the affirmative side.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT people.Name, debate.Date, debate.Venue
FROM people
JOIN debate_people ON people.People_ID = debate_people.People_ID
WHERE debate_people.If_Affirmative_Win = true;
```

Reference:
```sql
SELECT T3.Name ,  T2.Date ,  T2.Venue FROM debate_people AS T1 JOIN debate AS T2 ON T1.Debate_ID  =  T2.Debate_ID JOIN people AS T3 ON T1.Affirmative  =  T3.People_ID
```

## 149. train-b123520174d2cff9

Source: mp3_sql/data/train_memory.jsonl line 149

List the countries that have more than one mountain.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Country
FROM climber
WHERE Country = (
    SELECT Country
    FROM mountain
    GROUP BY Country
    HAVING COUNT(Country) > 1
);
```

Reference:
```sql
SELECT Country FROM mountain GROUP BY Country HAVING COUNT(*)  >  1
```

## 150. train-6cbf558cb723adfe

Source: mp3_sql/data/train_memory.jsonl line 150

Show the denomination of the school that has the most players.

Structural comparison: JOIN: 2 -> 1; GROUP BY: 0 -> 1; Aggregates: ['MAX'] -> ['COUNT']

Draft:
```sql
SELECT school.denomination
FROM player
JOIN school ON player.Player_ID = school.Player
JOIN school_performance ON school.School_Id = school_performance.School_Id
WHERE school_performance.Class_A = (SELECT MAX(Class_A) FROM school_performance)
ORDER BY school.denomination DESC
LIMIT 1;
```

Reference:
```sql
SELECT T2.Denomination FROM player AS T1 JOIN school AS T2 ON T1.School_ID  =  T2.School_ID GROUP BY T1.School_ID ORDER BY COUNT(*) DESC LIMIT 1
```

## 151. train-64c9e3bcdb06a181

Source: mp3_sql/data/train_memory.jsonl line 151

What are the names of gymnasts whose hometown is not "Santo Domingo"?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Name
FROM people
WHERE Hometown != 'Santo Domingo';
```

Reference:
```sql
SELECT T2.Name FROM gymnast AS T1 JOIN people AS T2 ON T1.Gymnast_ID  =  T2.People_ID WHERE T2.Hometown != "Santo Domingo"
```

## 152. train-92b07ee055b85bb7

Source: mp3_sql/data/train_memory.jsonl line 152

what is the average number of factories and maximum number of shops for manufacturers that opened before 1990.

Structural comparison: Aggregates: ['AVG', 'MAX'] -> ['max', 'avg']

Draft:
```sql
SELECT AVG(Num_of_Factories), MAX(Num_of_Shops)
FROM manufacturer
WHERE Open_Year < '1990';
```

Reference:
```sql
SELECT max(num_of_shops) ,  avg(Num_of_Factories) FROM manufacturer WHERE open_year  <  1990
```

## 153. train-0a8510716c02c7f6

Source: mp3_sql/data/train_memory.jsonl line 153

List the all the assets make, model, details by the disposed date ascendingly.

Structural comparison: Negation: 1 -> 0

Draft:
```sql
SELECT Assets.asset_make, Assets.asset_model, Assets.asset_details
FROM Assets
WHERE Assets.asset_disposed_date IS NOT NULL
ORDER BY Assets.asset_disposed_date ASC;
```

Reference:
```sql
SELECT asset_make ,  asset_model ,  asset_details FROM Assets ORDER BY asset_disposed_date ASC
```

## 154. train-4ee5662f50e8baeb

Source: mp3_sql/data/train_memory.jsonl line 154

Which customer made the largest amount of claim in a single claim? Return the customer details.

Structural comparison: JOIN: 3 -> 2; Aggregates: [] -> ['max']

Draft:
```sql
SELECT Customers.Customer_Details
FROM Claims_Documents
JOIN Claim_Headers ON Claims_Documents.Claim_ID = Claim_Headers.Claim_Header_ID
JOIN Claims_Processing ON Claims_Documents.Document_Type_Code = Claims_Processing.Claim_ID
JOIN Claims_Processing_Stages ON Claims_Processing.Claim_ID = Claims_Processing_Stages.Claim_Stage_ID
WHERE Claims_Processing.Claim_Outcome_Code = 'Success' AND Claims_Processing.Claim_Stage_ID = 1
AND Claims_Documents.Created_Date = Claims_Headers.Date_of_Claim
AND Claims_Documents.Created_Date = Claims_Headers.Date_of_Settlement
AND Claims_Documents.Amount_Claimed > Claims_Documents.Amount_Piad;
```

Reference:
```sql
SELECT t3.customer_details FROM claim_headers AS t1 JOIN policies AS t2 ON t1.policy_id  =  t2.policy_id JOIN customers AS t3 ON t2.customer_id  =  t3.customer_id WHERE t1.amount_claimed  =  (SELECT max(amount_claimed) FROM claim_headers)
```

## 155. train-d3a67caa1606380e

Source: mp3_sql/data/train_memory.jsonl line 155

Show the number of card types.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT card_type_code) AS number_of_card_types
FROM Customers_Cards;
```

Reference:
```sql
SELECT count(DISTINCT card_type_code) FROM Customers_Cards
```

## 156. train-384a880f928f8128

Source: mp3_sql/data/train_memory.jsonl line 156

What are the start and end dates for incidents with incident type code "NOISE"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT B.date_incident_start, B.date_incident_end
FROM Behavior_Incident B
WHERE B.incident_type_code = 'NOISE';
```

Reference:
```sql
SELECT date_incident_start ,  date_incident_end FROM Behavior_Incident WHERE incident_type_code  =  "NOISE"
```

## 157. train-d9c5ee069e3d5199

Source: mp3_sql/data/train_memory.jsonl line 157

What are the names of products with price at most 200?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Products.Name
FROM Products
WHERE Products.Price <= 200;
```

Reference:
```sql
SELECT name FROM products WHERE price  <=  200
```

## 158. train-a0f8d4e375bd5ac6

Source: mp3_sql/data/train_memory.jsonl line 158

For each party, return the name of the party and the number of delegates from that party.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT party.Party, COUNT(party.Party_ID) AS delegate_count
FROM party
JOIN election ON party.Party_ID = election.Party
GROUP BY party.Party;
```

Reference:
```sql
SELECT T2.Party ,  COUNT(*) FROM election AS T1 JOIN party AS T2 ON T1.Party  =  T2.Party_ID GROUP BY T1.Party
```

## 159. train-7b2e20350ce40046

Source: mp3_sql/data/train_memory.jsonl line 159

What is the average number of bank customers?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(customer.no_of_customers) AS average_number_of_bank_customers
FROM customer;
```

Reference:
```sql
SELECT avg(no_of_customers) FROM bank
```

## 160. train-fc28316bf4515a35

Source: mp3_sql/data/train_memory.jsonl line 160

What are the id and address of the shops which have a happy hour in May?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT HH_ID, member.Address
FROM happy_hour(HH_ID, Shop_ID, Month)
JOIN happy_hour_member(HH_ID, Member_ID) ON HH_ID
JOIN member(Member_ID) ON Member_ID
WHERE Month = 'May';
```

Reference:
```sql
SELECT t1.address ,  t1.shop_id FROM shop AS t1 JOIN happy_hour AS t2 ON t1.shop_id  =  t2.shop_id WHERE MONTH  =  'May'
```

## 161. train-f62f4658b8fa9b3a

Source: mp3_sql/data/train_memory.jsonl line 161

What is the average number of international passengers of all airports?

Structural comparison: JOIN: 2 -> 0; GROUP BY: 1 -> 0

Draft:
```sql
SELECT AVG(airport.Airport_Name) AS Average_International_Passengers
FROM airport_airport
JOIN airport ON airport_airport.Airport_ID = airport.Airport_ID
JOIN airport ON airport_airport.Airport_ID = airport.Airport_ID
GROUP BY airport_airport.Airport_ID;
```

Reference:
```sql
SELECT avg(International_Passengers) FROM airport
```

## 162. train-7fa54b7cce7d9c31

Source: mp3_sql/data/train_memory.jsonl line 162

What is the name of member in charge of greatest number of events?

Structural comparison: JOIN: 3 -> 1; GROUP BY: 0 -> 1; Negation: 1 -> 0; Aggregates: [] -> ['count']

Draft:
```sql
SELECT member.Member_Name
FROM member
JOIN party_events ON member.Member_ID = party_events.Member_in_charge_ID
JOIN party ON party.Party_ID = party_events.Party_ID
JOIN region ON party.Region_ID = region.Region_ID
WHERE party_events.Event_Name IS NOT NULL
ORDER BY party_events.Event_Name DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.member_name FROM member AS T1 JOIN party_events AS T2 ON T1.member_id  =  T2.member_in_charge_id GROUP BY T2.member_in_charge_id ORDER BY count(*) DESC LIMIT 1
```

## 163. train-e4a94ee5bc74b013

Source: mp3_sql/data/train_memory.jsonl line 163

Find the types and details for all premises and order by the premise type.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Mailshot_Customers.mailshot_customer_date, Mailshot_Customers.outcome_code, Mailshot_Customers.mailshot_id, Mailshot_Customers.product_category
FROM Mailshot_Customers
ORDER BY Mailshot_Customers.outcome_code, Mailshot_Customers.mailshot_id, Mailshot_Customers.product_category;
```

Reference:
```sql
SELECT premises_type ,  premise_details FROM premises ORDER BY premises_type
```

## 164. train-73816ebb1a368323

Source: mp3_sql/data/train_memory.jsonl line 164

List the most common type of Status across cities.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Status
FROM city
ORDER BY Status ASC
LIMIT 1;
```

Reference:
```sql
SELECT Status FROM city GROUP BY Status ORDER BY COUNT(*) DESC LIMIT 1
```

## 165. train-a9c8daaca663f3ac

Source: mp3_sql/data/train_memory.jsonl line 165

Find the names of stadiums which have never had any event.

Structural comparison: Negation: 0 -> 1

Draft:
```sql
SELECT stadium.name
FROM stadium
WHERE stadium.Opening_year IS NULL;
```

Reference:
```sql
SELECT name FROM stadium WHERE id NOT IN (SELECT stadium_id FROM event)
```

## 166. train-829265a9041be102

Source: mp3_sql/data/train_memory.jsonl line 166

Find the id and local authority of the station whose maximum precipitation is higher than 50.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['max']

Draft:
```sql
SELECT train_id, local_authority
FROM train
JOIN station ON train.origin = station.id
WHERE precipitation > 50;
```

Reference:
```sql
SELECT t2.id ,  t2.local_authority FROM weekly_weather AS t1 JOIN station AS t2 ON t1.station_id  =  t2.id GROUP BY t1.station_id HAVING max(t1.precipitation)  >  50
```

## 167. train-7c33438e1d6ba11e

Source: mp3_sql/data/train_memory.jsonl line 167

Report all majors that have less than 3 students.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Major
FROM Student
WHERE Major < 3;
```

Reference:
```sql
SELECT Major FROM STUDENT GROUP BY Major HAVING COUNT(*)  <  3
```

## 168. train-91a674892b748205

Source: mp3_sql/data/train_memory.jsonl line 168

How many games has each stadium held?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT stadium.id, COUNT(game.id) AS total_games
FROM stadium
JOIN game ON stadium.id = game.stadium_id
GROUP BY stadium.id;
```

Reference:
```sql
SELECT T1.id ,  count(*) FROM stadium AS T1 JOIN game AS T2 ON T1.id  =  T2.stadium_id GROUP BY T1.id
```

## 169. train-eff3577ca327097f

Source: mp3_sql/data/train_memory.jsonl line 169

Find the maximum and total number of followers of all users.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT MAX(f1), SUM(f1) AS total_followers
FROM user_profiles;
```

Reference:
```sql
SELECT max(followers) ,  sum(followers) FROM user_profiles
```

## 170. train-ca8f3360e9703bd4

Source: mp3_sql/data/train_memory.jsonl line 170

What is the title, phone number and hire date for the employee named Nancy Edwards?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT artists.name, employees.phone, employees.hire_date
FROM artists
JOIN employees ON artists.id = employees.artist_id
WHERE employees.first_name = 'Nancy' AND employees.last_name = 'Edwards';
```

Reference:
```sql
SELECT title ,  phone ,  hire_date FROM employees WHERE first_name = "Nancy" AND last_name = "Edwards";
```

## 171. train-82f6d7233d8dc210

Source: mp3_sql/data/train_memory.jsonl line 171

What is the name of the shop that has the greatest quantity of devices in stock?

Structural comparison: GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> ['SUM']

Draft:
```sql
SELECT shop.Shop_Name
FROM shop
JOIN stock ON shop.Shop_ID = stock.Shop_ID
WHERE stock.Quantity IS MAX(Quantity);
```

Reference:
```sql
SELECT T2.Shop_Name FROM stock AS T1 JOIN shop AS T2 ON T1.Shop_ID  =  T2.Shop_ID GROUP BY T1.Shop_ID ORDER BY SUM(T1.quantity) DESC LIMIT 1
```

## 172. train-4344583d243d4219

Source: mp3_sql/data/train_memory.jsonl line 172

Show the ids of the students who don't participate in any activity.

Structural comparison: JOIN: 2 -> 0; GROUP BY: 1 -> 0; HAVING: 1 -> 0; DISTINCT: 1 -> 0; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT DISTINCT Student.StuID
FROM Student
WHERE Student.StuID NOT IN (
    SELECT stuid
    FROM Participates_in
    JOIN Activity ON Participates_in.actid = Activity.actid
    JOIN Faculty ON Faculty.FacID = Participates_in.FacID
    GROUP BY Faculty.FacID, Activity.actid
    HAVING Faculty.FacID IS NULL OR Activity.actid IS NULL
);
```

Reference:
```sql
SELECT StuID FROM Student EXCEPT SELECT StuID FROM Participates_in
```

## 173. train-af113bd80cf364a0

Source: mp3_sql/data/train_memory.jsonl line 173

What are the email addresses and date of births for all customers who have a first name of Carole?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Customers.email_address, Customers.date_of_birth
FROM Customers
WHERE Customers.first_name = 'Carole';
```

Reference:
```sql
SELECT email_address ,  date_of_birth FROM Customers WHERE first_name = "Carole"
```

## 174. train-afb78823ede98e59

Source: mp3_sql/data/train_memory.jsonl line 174

Find the ids and names of stations from which at least 200 trips started.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT station.id, station.name
FROM station
JOIN trip ON station.id = trip.start_station_id
WHERE bikes_available >= 200;
```

Reference:
```sql
SELECT start_station_id ,  start_station_name FROM trip GROUP BY start_station_name HAVING COUNT(*)  >=  200
```

## 175. train-24c12ba31c45b3c1

Source: mp3_sql/data/train_memory.jsonl line 175

Find products with max page size as "A4" or pages per minute color smaller than 5.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT product.product_id
FROM product
WHERE product.dimensions = 'A4'
  OR product.dpi < 5;
```

Reference:
```sql
SELECT product FROM product WHERE max_page_size  =  "A4" OR pages_per_minute_color  <  5
```

## 176. train-7ee60110adfc378b

Source: mp3_sql/data/train_memory.jsonl line 176

What is the document status description of the document with id 1?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Ref_Document_Status.document_status_description
FROM Documents document
JOIN Document_Drafts draft ON document.document_id = draft.draft_number
JOIN Ref_Document_Status ON document.document_id = draft.document_id
WHERE document.document_id = 1;
```

Reference:
```sql
SELECT Ref_Document_Status.document_status_description FROM Ref_Document_Status JOIN Documents ON Documents.document_status_code = Ref_Document_Status.document_status_code WHERE Documents.document_id = 1;
```

## 177. train-1a0eeaaa411f11ae

Source: mp3_sql/data/train_memory.jsonl line 177

What is the id of the event with the most participants?

Structural comparison: JOIN: 2 -> 0; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Events.Event_ID
FROM Events
JOIN Participants_in_Events ON Events.Event_ID = Participants_in_Events.Event_ID
JOIN Participants ON Participants_in_Events.Participant_ID = Participants.Participant_ID
GROUP BY Events.Event_ID
ORDER BY Participants_in_Events.PARTICIPANT_COUNT DESC
LIMIT 1;
```

Reference:
```sql
SELECT Event_ID FROM Participants_in_Events GROUP BY Event_ID ORDER BY count(*) DESC LIMIT 1
```

## 178. train-2afb362aad6d894e

Source: mp3_sql/data/train_memory.jsonl line 178

Show all the locations where some cinemas were opened in both year 2010 and year 2011.

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT cinema.Location
FROM cinema
JOIN schedule ON cinema.Cinema_ID = schedule.Cinema_ID
WHERE schedule.Openning_year IN (2010, 2011);
```

Reference:
```sql
SELECT LOCATION FROM cinema WHERE openning_year  =  2010 INTERSECT SELECT LOCATION FROM cinema WHERE openning_year  =  2011
```

## 179. train-089b7c47a0376925

Source: mp3_sql/data/train_memory.jsonl line 179

Which claims caused more than 2 settlements or have the maximum claim value? List the date the claim was made and the claim id.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; ORDER BY: 1 -> 0; Set operations: 0 -> 1; Aggregates: ['MAX'] -> ['count', 'max']

Draft:
```sql
SELECT Claims.Claim_ID, Claims.Date_Claim_Made
FROM Claims
JOIN Payments ON Claims.Claim_ID = Payments.Settlement_ID
JOIN Settlements ON Payments.Settlement_ID = Settlements.Settlement_ID
WHERE Payments.Amount_Payment > 2
OR Payments.Amount_Payment = (SELECT MAX(Amount_Payment) FROM Payments)
ORDER BY Claims.Date_Claim_Made;
```

Reference:
```sql
SELECT T1.Date_Claim_Made ,  T1.Claim_id FROM Claims AS T1 JOIN Settlements AS T2 ON T1.Claim_id  =  T2.Claim_id GROUP BY T1.Claim_id HAVING count(*)  >  2 UNION SELECT T1.Date_Claim_Made ,  T1.Claim_id FROM Claims AS T1 JOIN Settlements AS T2 ON T1.Claim_id  =  T2.Claim_id WHERE T1.Amount_Claimed  =  ( SELECT max(Amount_Claimed) FROM Claims )
```

## 180. train-7be7c8ec29e5b05f

Source: mp3_sql/data/train_memory.jsonl line 180

Find the names of departments that are located in Houston.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Dname
FROM department
WHERE Dlocation = 'Houston';
```

Reference:
```sql
SELECT t1.dname FROM department AS t1 JOIN dept_locations AS t2 ON t1.dnumber  =  t2.dnumber WHERE t2.dlocation  =  'Houston'
```

## 181. train-e5eec3f0c142e787

Source: mp3_sql/data/train_memory.jsonl line 181

What are the companies and investors that correspond to each entrepreneur?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT entrepreneur.Company, entrepreneur.Investor
FROM entrepreneur
JOIN people ON entrepreneur.People_ID = people.People_ID;
```

Reference:
```sql
SELECT Company ,  Investor FROM entrepreneur
```

## 182. train-a6b239593dec7901

Source: mp3_sql/data/train_memory.jsonl line 182

What is the total balance of savings accounts not belonging to someone with the name Brown?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT SUM(SAVINGS.custid.balance) AS total_balance
FROM SAVINGS
WHERE SAVINGS.custid NOT IN (
    SELECT custid
    FROM ACCOUNTS
    WHERE name = 'Brown'
);
```

Reference:
```sql
SELECT sum(T2.balance) FROM accounts AS T1 JOIN savings AS T2 ON T1.custid  =  T2.custid WHERE T1.name != 'Brown'
```

## 183. train-9004a818804a1742

Source: mp3_sql/data/train_memory.jsonl line 183

What is the entry name of the most expensive catalog (in USD)?

Structural comparison: JOIN: 2 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT catalog_entry_name
FROM Catalog_Contents
JOIN Catalog_Structure ON Catalog_Contents.catalog_level_number = Catalog_Structure.catalog_level_number
JOIN Catalogs ON Catalog_Structure.catalog_id = Catalogs.catalog_id
WHERE price_in_dollars > (SELECT price_in_dollars FROM Catalog_Contents WHERE price_in_dollars = (SELECT MAX(price_in_dollars) FROM Catalog_Contents));
```

Reference:
```sql
SELECT catalog_entry_name FROM catalog_contents ORDER BY price_in_dollars DESC LIMIT 1
```

## 184. train-21e88476ece12ac7

Source: mp3_sql/data/train_memory.jsonl line 184

Find the name of the user who gives the most reviews.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT useracct.name
FROM useracct
JOIN review ON useracct.u_id = review.a_id
ORDER BY review.i_id ASC
LIMIT 1;
```

Reference:
```sql
SELECT T1.name FROM useracct AS T1 JOIN review AS T2 ON T1.u_id  =  T2.u_id GROUP BY T2.u_id ORDER BY count(*) DESC LIMIT 1
```

## 185. train-fc6553339bc9f5a3

Source: mp3_sql/data/train_memory.jsonl line 185

the names of models that launched between 2002 and 2004.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT p.Company_name
FROM phone p
WHERE p.Date BETWEEN '2002-01-01' AND '2004-12-31'
  AND p.chip_model.Model_name IN (
    SELECT Model_name
    FROM chip_model
    WHERE Launch_year BETWEEN 2002 AND 2004
  );
```

Reference:
```sql
SELECT Model_name FROM chip_model WHERE Launch_year BETWEEN 2002 AND 2004;
```

## 186. train-bda6eea05fb177de

Source: mp3_sql/data/train_memory.jsonl line 186

display the first and last name, department, city, and state province for each employee.

Structural comparison: JOIN: 3 -> 2

Draft:
```sql
SELECT employees.FIRST_NAME, employees.DEPARTMENT_ID, employees.CITY, employees.STATE_PROVINCE
FROM employees
JOIN departments ON employees.DEPARTMENT_ID = departments.DEPARTMENT_ID
JOIN locations ON departments.LOCATION_ID = locations.LOCATION_ID
JOIN countries ON locations.COUNTRY_ID = countries.COUNTRY_ID
```

Reference:
```sql
SELECT T1.first_name ,  T1.last_name ,  T2.department_name ,  T3.city ,  T3.state_province FROM employees AS T1 JOIN departments AS T2 ON T1.department_id  =  T2.department_id JOIN locations AS T3 ON T2.location_id  =  T3.location_id
```

## 187. train-44c9bc13afd05dd6

Source: mp3_sql/data/train_memory.jsonl line 187

Find the name of services that have been used for more than 2 times in first notification of loss.

Structural comparison: JOIN: 5 -> 1; Negation: 2 -> 0

Draft:
```sql
SELECT Services.Service_name
FROM First_Notification_of_Loss
JOIN Customers_Policies ON First_Notification_of_Loss.FNOL_ID = Customers_Policies.FNOL_ID
JOIN Customers ON Customers_Policies.Customer_ID = Customers.Customer_ID
JOIN Available_Policies ON Customers_Policies.Policy_ID = Available_Policies.Policy_ID
JOIN Claims ON Customers_Policies.Policy_ID = Claims.Claim_ID
JOIN Settlements ON Claims.Claim_ID = Settlements.Claim_ID
WHERE Settlements.Effective_Date IS NOT NULL AND Claims.Claim_ID IN (
    SELECT Claim_ID
    FROM Claims
    WHERE Effective_Date IS NOT NULL
    GROUP BY Claim_ID
    HAVING COUNT(Settlements.Settlement_ID) > 2
);
```

Reference:
```sql
SELECT t2.service_name FROM first_notification_of_loss AS t1 JOIN services AS t2 ON t1.service_id  =  t2.service_id GROUP BY t1.service_id HAVING count(*)  >  2
```

## 188. train-a8384325090fb379

Source: mp3_sql/data/train_memory.jsonl line 188

Show the employee ids and the number of documents destroyed by each employee.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Employees.Employee_ID, COUNT(Documents_to_be_Destroyed.Document_ID) AS num_destroyed
FROM Employees
JOIN Documents_to_be_Destroyed ON Employees.Employee_ID = Documents_to_be_Destroyed.Destruction_Authorised_by_Employee_ID
GROUP BY Employees.Employee_ID;
```

Reference:
```sql
SELECT Destroyed_by_Employee_ID ,  count(*) FROM Documents_to_be_destroyed GROUP BY Destroyed_by_Employee_ID
```

## 189. train-239dcd874a15c96d

Source: mp3_sql/data/train_memory.jsonl line 189

What are the ids of the problems which are reported after 1978-06-26?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Problem_Log.problem_id
FROM Problem_Log
WHERE log_entry_date >= '1978-06-26'
```

Reference:
```sql
SELECT problem_id FROM problems WHERE date_problem_reported > "1978-06-26"
```

## 190. train-61692fa742929504

Source: mp3_sql/data/train_memory.jsonl line 190

What is the description of the product named "Chocolate"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Products.product_description
FROM Products
WHERE product_name = 'Chocolate';
```

Reference:
```sql
SELECT product_description FROM products WHERE product_name  =  "Chocolate"
```

## 191. train-e4ffac9f336af8a9

Source: mp3_sql/data/train_memory.jsonl line 191

What are the names of scientists who are assigned to any project?

Structural comparison: JOIN: 2 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Scientists.Name
FROM AssignedTo
JOIN Projects ON AssignedTo.Project = Projects.Code
JOIN Scientists ON AssignedTo.Scientist = Scientists.SSN
WHERE Projects.Code IS NOT NULL;
```

Reference:
```sql
SELECT T2.name FROM assignedto AS T1 JOIN scientists AS T2 ON T1.scientist  =  T2.ssn
```

## 192. train-52ebf9fbdc4740b5

Source: mp3_sql/data/train_memory.jsonl line 192

Show the locations that have at least two performances.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT performance.Location
FROM member_attendance
JOIN performance ON member_attendance.Member_ID = performance.Member_ID
WHERE performance.Attendance >= 2;
```

Reference:
```sql
SELECT LOCATION FROM performance GROUP BY LOCATION HAVING COUNT(*)  >=  2
```

## 193. train-df63b255e423f6da

Source: mp3_sql/data/train_memory.jsonl line 193

Which club has the most members majoring in "600"?

Structural comparison: JOIN: 1 -> 2; HAVING: 1 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['COUNT', 'COUNT'] -> ['count']

Draft:
```sql
SELECT Club.ClubID, Club.ClubName, COUNT(Member_of_club.StuID) AS total_members
FROM Club
JOIN Member_of_club ON Club.ClubID = Member_of_club.ClubID
GROUP BY Club.ClubID
HAVING COUNT(Member_of_club.StuID) > 0
WHERE Member_of_club.Position = '600';
```

Reference:
```sql
SELECT t1.clubname FROM club AS t1 JOIN member_of_club AS t2 ON t1.clubid  =  t2.clubid JOIN student AS t3 ON t2.stuid  =  t3.stuid WHERE t3.major  =  "600" GROUP BY t1.clubname ORDER BY count(*) DESC LIMIT 1
```

## 194. train-cfa422e9315651d0

Source: mp3_sql/data/train_memory.jsonl line 194

What are the id and name of the photos for mountains?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT photos.id, photos.name
FROM photos
JOIN camera_lens ON photos.camera_lens_id = camera_lens.id
JOIN mountain ON photos.mountain_id = mountain.id
```

Reference:
```sql
SELECT T1.id ,  T1.name FROM mountain AS T1 JOIN photos AS T2 ON T1.id  =  T2.mountain_id WHERE T1.height  >  4000
```

## 195. train-a07028ac9f8a06b5

Source: mp3_sql/data/train_memory.jsonl line 195

Find id of the candidate who most recently accessed the course?

Structural comparison: JOIN: 2 -> 0; Negation: 2 -> 0

Draft:
```sql
SELECT Students.student_id
FROM Students
JOIN Student_Course_Attendance ON Students.student_id = Student_Course_Attendance.student_id
JOIN Student_Course_Registrations ON Student_Course_Attendance.course_id = Student_Course_Registrations.course_id
WHERE Student_Course_Registrations.registration_date IS NOT NULL
  AND Student_Course_Attendance.date_of_attendance IS NOT NULL
  AND Student_Course_Attendance.date_of_attendance > Student_Course_Registrations.registration_date
ORDER BY Student_Course_Registrations.registration_date DESC
LIMIT 1;
```

Reference:
```sql
SELECT candidate_id FROM candidate_assessments ORDER BY assessment_date DESC LIMIT 1
```

## 196. train-af5a82784c670851

Source: mp3_sql/data/train_memory.jsonl line 196

List names for drivers from Hartford city and younger than 40.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT driver.Name
FROM driver
WHERE driver.Home_city = 'Hartford' AND driver.Age < 40;
```

Reference:
```sql
SELECT name FROM driver WHERE home_city  =  'Hartford' AND age  <  40
```

## 197. train-04b59d6b671c9e9d

Source: mp3_sql/data/train_memory.jsonl line 197

Which department has more than 1 head at a time? List the id, name and the number of heads.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count', 'count']

Draft:
```sql
SELECT head.head_ID, head.name, management.head_ID
FROM head
JOIN management ON head.head_ID = management.head_ID
WHERE management.department_ID = department.Department_ID
AND management.temporary_acting = 'Yes'
AND department.Ranking > 1;
```

Reference:
```sql
SELECT T1.department_id ,  T1.name ,  count(*) FROM management AS T2 JOIN department AS T1 ON T1.department_id  =  T2.department_id GROUP BY T1.department_id HAVING count(*)  >  1
```

## 198. train-b1089024e31f1959

Source: mp3_sql/data/train_memory.jsonl line 198

What is the name of the track that has had the greatest number of races?

Structural comparison: GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT track.Name
FROM race
JOIN track ON race.Track_ID = track.Track_ID
WHERE race.Class = 'Greatest' OR race.Class = 'Most Races';
```

Reference:
```sql
SELECT T2.name FROM race AS T1 JOIN track AS T2 ON T1.track_id  =  T2.track_id GROUP BY T1.track_id ORDER BY count(*) DESC LIMIT 1
```

## 199. train-d9baea59a1f39500

Source: mp3_sql/data/train_memory.jsonl line 199

Please show the team that has the most number of technicians.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT technician.Team
FROM technician
ORDER BY technician.Team ASC
LIMIT 1;
```

Reference:
```sql
SELECT Team FROM technician GROUP BY Team ORDER BY COUNT(*) DESC LIMIT 1
```

## 200. train-b1ceacaa0b42325a

Source: mp3_sql/data/train_memory.jsonl line 200

For each director who directed more than one movie, what are the titles and dates of release for all those movies?

Structural comparison: GROUP BY: 1 -> 0; HAVING: 1 -> 0; ORDER BY: 1 -> 0; Negation: 3 -> 1

Draft:
```sql
SELECT m.title, r.ratingDate
FROM Movie m
JOIN Rating r ON m.mID = r.mID
WHERE r.director IS NOT NULL
GROUP BY m.mID, m.title, r.ratingDate
HAVING r.director IS NOT NULL AND r.director != 'NULL'
ORDER BY m.title, r.ratingDate;
```

Reference:
```sql
SELECT T1.title ,  T1.year FROM Movie AS T1 JOIN Movie AS T2 ON T1.director  =  T2.director WHERE T1.title != T2.title
```

## 201. train-ac3fed335c4052f1

Source: mp3_sql/data/train_memory.jsonl line 201

Show names of musicals and the number of actors who have appeared in the musicals.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT musical.Name, COUNT(actor.Actor_ID) AS num_actors
FROM musical
JOIN actor ON musical.Musical_ID = actor.Musical_ID
GROUP BY musical.Name;
```

Reference:
```sql
SELECT T2.Name ,  COUNT(*) FROM actor AS T1 JOIN musical AS T2 ON T1.Musical_ID  =  T2.Musical_ID GROUP BY T1.Musical_ID
```

## 202. train-511bf511d7c2d431

Source: mp3_sql/data/train_memory.jsonl line 202

What is maximum group equity shareholding of the companies?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT MAX(operate_company.Group_Equity_Shareholding) AS max_group_equity_shareholding
FROM flight
JOIN operate_company ON flight.airport_id = operate_company.id;
```

Reference:
```sql
SELECT max(group_equity_shareholding) FROM operate_company
```

## 203. train-0e4af6c00ed999c4

Source: mp3_sql/data/train_memory.jsonl line 203

What are the names of the ships that are not involved in any missions?

Structural comparison: Negation: 0 -> 1

Draft:
```sql
SELECT Name
FROM mission
WHERE Ship_ID IS NULL;
```

Reference:
```sql
SELECT Name FROM ship WHERE Ship_ID NOT IN (SELECT Ship_ID FROM mission)
```

## 204. train-03d7340a164dee19

Source: mp3_sql/data/train_memory.jsonl line 204

List the names of products that are not in any event.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Products.Product_Name
FROM Products
WHERE NOT EXISTS (
    SELECT 1
    FROM Products_in_Events
    WHERE Products.Product_ID = Products.Included_Product_ID
);
```

Reference:
```sql
SELECT Product_Name FROM Products WHERE Product_ID NOT IN (SELECT Product_ID FROM Products_in_Events)
```

## 205. train-a483f0b3bb0f3c0a

Source: mp3_sql/data/train_memory.jsonl line 205

What is the maximum number that a certain service is provided? List the service id, details and number.

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['COUNT'] -> ['count', 'count']

Draft:
```sql
SELECT Services.service_id, Services.service_details, COUNT(Services.service_id) AS number
FROM Services
JOIN Timed_Status_of_Things ON Services.service_id = Timed_Status_of_Things thing_id
GROUP BY Services.service_id;
```

Reference:
```sql
SELECT T1.service_id ,  T1.service_details ,  count(*) FROM Services AS T1 JOIN Residents_Services AS T2 ON T1.service_id  =  T2.service_id GROUP BY T1.service_id ORDER BY count(*) DESC LIMIT 1
```

## 206. train-3477be4fb3800349

Source: mp3_sql/data/train_memory.jsonl line 206

List all countries of markets in descending order of number of cities.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT market.Country, market.Number_cities
FROM film_market_estimation
JOIN market ON film_market_estimation.Film_ID = film.Film_ID
ORDER BY market.Number_cities DESC;
```

Reference:
```sql
SELECT Country FROM market ORDER BY Number_cities DESC
```

## 207. train-c52ad7a1e49dd6fb

Source: mp3_sql/data/train_memory.jsonl line 207

What are the grapes, appelations, and wines with scores above 93, sorted by Name?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT grapes.Grape, wine.Appelation, wine.Name
FROM grapes
JOIN wine ON grapes.Grape = wine.Grape
WHERE wine.Score > 93
ORDER BY wine.Name;
```

Reference:
```sql
SELECT Grape ,  Appelation ,  Name FROM WINE WHERE Score  >  93 ORDER BY Name
```

## 208. train-da24e10f55f3b9af

Source: mp3_sql/data/train_memory.jsonl line 208

What is the id and trade name of the medicines can interact with at least 3 enzymes?

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1

Draft:
```sql
SELECT medicine.id, medicine.name AS trade_name
FROM medicine
JOIN medicine_enzyme_interaction ON medicine.id = medicine_enzyme_interaction.medicine_id
WHERE medicine_enzyme_interaction.interaction_type = 'interact' AND COUNT(medicine_enzyme_interaction.enzyme_id) >= 3;
```

Reference:
```sql
SELECT T1.id ,  T1.trade_name FROM medicine AS T1 JOIN medicine_enzyme_interaction AS T2 ON T2.medicine_id  =  T1.id GROUP BY T1.id HAVING COUNT(*)  >=  3
```

## 209. train-58556cd4739b5d20

Source: mp3_sql/data/train_memory.jsonl line 209

Find the schools that were either founded after 1850 or public.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT u.School
FROM university u
WHERE u.Founded > 1850 OR u.Affiliation = 'Public';
```

Reference:
```sql
SELECT school FROM university WHERE founded  >  1850 OR affiliation  =  'Public'
```

## 210. train-831cb75f40a29430

Source: mp3_sql/data/train_memory.jsonl line 210

What are the draft pick numbers and draft classes for players who play the Defender position?

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT match_season.Draft_Pick_Number, match_season.Draft_Class
FROM match_season
JOIN player ON match_season.Player = player.Player
JOIN team ON match_season.Country = country.Country_id
WHERE Position = 'Defender';
```

Reference:
```sql
SELECT Draft_Pick_Number ,  Draft_Class FROM match_season WHERE POSITION  =  "Defender"
```

## 211. train-e8553df1a5388af1

Source: mp3_sql/data/train_memory.jsonl line 211

Show the themes of parties and the names of the party hosts.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT party.Party_Theme, host.Name
FROM party
JOIN party_host ON party.Party_ID = party_host.Party_ID
JOIN host ON party_host.Host_ID = host.Host_ID;
```

Reference:
```sql
SELECT T3.Party_Theme ,  T2.Name FROM party_host AS T1 JOIN HOST AS T2 ON T1.Host_ID  =  T2.Host_ID JOIN party AS T3 ON T1.Party_ID  =  T3.Party_ID
```

## 212. train-fc903a50b5b0b68f

Source: mp3_sql/data/train_memory.jsonl line 212

What is the last name of the author that has published the most papers?

Structural comparison: Aggregates: [] -> ['count']

Draft:
```sql
SELECT Authors.lname
FROM Authors
JOIN Authorship ON Authors.authID = Authorship.authID
JOIN Papers ON Authorship.paperID = Papers.paperID
GROUP BY Authors.authID
ORDER BY Papers.paperID DESC
LIMIT 1;
```

Reference:
```sql
SELECT t1.lname FROM authors AS t1 JOIN authorship AS t2 ON t1.authid  =  t2.authid JOIN papers AS t3 ON t2.paperid  =  t3.paperid GROUP BY t1.fname ,  t1.lname ORDER BY count(*) DESC LIMIT 1
```

## 213. train-140ed5becc0dfa18

Source: mp3_sql/data/train_memory.jsonl line 213

List the names of companies in descending order of market value.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name
FROM Companies
ORDER BY Market_Value_billion DESC;
```

Reference:
```sql
SELECT name FROM Companies ORDER BY Market_Value_billion DESC
```

## 214. train-8ad882f6888a5014

Source: mp3_sql/data/train_memory.jsonl line 214

What is the sport with the most scholarship students?

Structural comparison: Aggregates: ['COUNT', 'COUNT'] -> ['count']

Draft:
```sql
SELECT SportName, COUNT(*) AS scholarship_students
FROM SportsInfo
GROUP BY SportName
ORDER BY COUNT(*) DESC
LIMIT 1;
```

Reference:
```sql
SELECT sportname FROM Sportsinfo WHERE onscholarship  =  'Y' GROUP BY sportname ORDER BY count(*) DESC LIMIT 1
```

## 215. train-9fee80045b000f87

Source: mp3_sql/data/train_memory.jsonl line 215

List the authors who do not have submission to any workshop.

Structural comparison: Negation: 0 -> 1

Draft:
```sql
SELECT submission.Author
FROM submission
WHERE submission.Submission_ID IS NULL
```

Reference:
```sql
SELECT Author FROM submission WHERE Submission_ID NOT IN (SELECT Submission_ID FROM acceptance)
```

## 216. train-ccf08e7bb66a0af3

Source: mp3_sql/data/train_memory.jsonl line 216

Which major has most number of students?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Major
FROM Student
GROUP BY Major
ORDER BY COUNT(*) DESC
LIMIT 1;
```

Reference:
```sql
SELECT major FROM Student GROUP BY major ORDER BY count(*) DESC LIMIT 1
```

## 217. train-d1c40d837ce24a52

Source: mp3_sql/data/train_memory.jsonl line 217

How many books are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM book;
```

Reference:
```sql
SELECT count(*) FROM book
```

## 218. train-b84fb522b942b8cf

Source: mp3_sql/data/train_memory.jsonl line 218

Find the names of the trains that do not pass any station located in London.

Structural comparison: JOIN: 0 -> 2; Negation: 0 -> 1

Draft:
```sql
SELECT train.Name
FROM train
WHERE train.Time IS NULL OR train.Service IS NULL
AND train.Station_ID IN (
    SELECT Station_ID
    FROM train_station
    WHERE Location = 'London'
);
```

Reference:
```sql
SELECT T2.name FROM train_station AS T1 JOIN train AS T2 ON T1.train_id  =  T2.train_id WHERE T1.station_id NOT IN (SELECT T4.station_id FROM train_station AS T3 JOIN station AS T4 ON T3.station_id  =  T4.station_id WHERE t4.location  =  "London")
```

## 219. train-365bd7366e3b5402

Source: mp3_sql/data/train_memory.jsonl line 219

Find the names of the candidates whose support percentage is lower than their oppose rate.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Name
FROM candidate
WHERE Support_rate < Oppose_rate;
```

Reference:
```sql
SELECT t1.name FROM people AS t1 JOIN candidate AS t2 ON t1.people_id  =  t2.people_id WHERE t2.support_rate  <  t2.oppose_rate
```

## 220. train-26def40182b53861

Source: mp3_sql/data/train_memory.jsonl line 220

Show the total number of rooms of the apartments in the building with short name "Columbus Square".

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT SUM(room_count) AS total_rooms
FROM Apartments
WHERE building_id = (SELECT building_id FROM Apartment_Buildings WHERE building_short_name = 'Columbus Square');
```

Reference:
```sql
SELECT sum(T2.room_count) FROM Apartment_Buildings AS T1 JOIN Apartments AS T2 ON T1.building_id  =  T2.building_id WHERE T1.building_short_name  =  "Columbus Square"
```

## 221. train-cf56d881367633d1

Source: mp3_sql/data/train_memory.jsonl line 221

What are the ids of all employees that don't have certificates?

Structural comparison: JOIN: 1 -> 0; GROUP BY: 1 -> 0; HAVING: 1 -> 0; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT certificate.eid
FROM certificate
WHERE certificate.eid NOT IN (
    SELECT aid
    FROM aircraft
    JOIN certificate ON aircraft.aid = certificate.aid
    GROUP BY certificate.eid
    HAVING certificate.eid IS NULL
);
```

Reference:
```sql
SELECT eid FROM Employee EXCEPT SELECT eid FROM Certificate
```

## 222. train-cddc748b5b5c8790

Source: mp3_sql/data/train_memory.jsonl line 222

For the airline ids with the top 10 most routes operated, what are their names?

Structural comparison: JOIN: 0 -> 1; GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT airlines.name
FROM airlines
WHERE airlines.alid IN (
    SELECT alid
    FROM routes
    ORDER BY routes.alid DESC
    LIMIT 10
);
```

Reference:
```sql
SELECT T1.name ,  T2.alid FROM airlines AS T1 JOIN routes AS T2 ON T1.alid  =  T2.alid GROUP BY T2.alid ORDER BY count(*) DESC LIMIT 10
```

## 223. train-ad04233f6d60d521

Source: mp3_sql/data/train_memory.jsonl line 223

What are the minimum and maximum vote percents of elections?

Structural comparison: Aggregates: ['MAX', 'MIN'] -> ['min', 'max']

Draft:
```sql
SELECT MAX(Vote_Percent), MIN(Vote_Percent)
FROM election;
```

Reference:
```sql
SELECT min(Vote_Percent) ,  max(Vote_Percent) FROM election
```

## 224. train-6ac5f12af6e1f380

Source: mp3_sql/data/train_memory.jsonl line 224

Show the names of phones that have total number of stocks bigger than 2000, in descending order of the total number of stocks.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['sum', 'sum']

Draft:
```sql
SELECT phone.Name
FROM phone
JOIN phone_market ON phone.Phone_ID = phone_market.Phone_ID
WHERE phone_market.Num_of_stock > 2000
ORDER BY phone_market.Num_of_stock DESC;
```

Reference:
```sql
SELECT T2.Name FROM phone_market AS T1 JOIN phone AS T2 ON T1.Phone_ID  =  T2.Phone_ID GROUP BY T2.Name HAVING sum(T1.Num_of_stock)  >=  2000 ORDER BY sum(T1.Num_of_stock) DESC
```

## 225. train-e0969c7bfcaf14aa

Source: mp3_sql/data/train_memory.jsonl line 225

What is the name and building of the departments whose budget is more than the average budget?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT course.title, classroom.building
FROM course
JOIN department ON course.dept_name = department.dept_name
WHERE department.budget > (SELECT AVG(budget) FROM department);
```

Reference:
```sql
SELECT dept_name ,  building FROM department WHERE budget  >  (SELECT avg(budget) FROM department)
```

## 226. train-2ebc626532d3dc43

Source: mp3_sql/data/train_memory.jsonl line 226

Find names and ids of all documents with document type code BK.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Documents.Document_Name, Documents.Document_ID
FROM Documents
WHERE Document_Type_Code = 'BK';
```

Reference:
```sql
SELECT document_name ,  document_id FROM Documents WHERE document_type_code  =  "BK"
```

## 227. train-3d49e6f049fa1aea

Source: mp3_sql/data/train_memory.jsonl line 227

What are the full names of actors who had roles in more than 30 films?

Structural comparison: JOIN: 4 -> 1; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT actor.first_name, actor.last_name
FROM actor
JOIN film_actor ON actor.actor_id = film_actor.actor_id
JOIN film ON film_actor.film_id = film.film_id
JOIN film_category ON film.film_id = film_category.film_id
JOIN category ON film_category.category_id = category.category_id
WHERE film.length > 30 AND film.rating >= 8.0;
```

Reference:
```sql
SELECT T2.first_name ,  T2.last_name FROM film_actor AS T1 JOIN actor AS T2 ON T1.actor_id  =  T2.actor_id GROUP BY T2.actor_id HAVING count(*)  >  30
```

## 228. train-9eecae6f4f4861f2

Source: mp3_sql/data/train_memory.jsonl line 228

Find the name and position of the head of the department with the least employees.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Physician.Name, Physician.Position
FROM Physician
JOIN Department ON Physician.EmployeeID = Department.Head
WHERE Department.Name = (
    SELECT Name
    FROM Department
    ORDER BY Department.DepartmentID, Department.Name
    LIMIT 1
)
```

Reference:
```sql
SELECT T2.name ,  T2.position FROM department AS T1 JOIN physician AS T2 ON T1.head  =  T2.EmployeeID GROUP BY departmentID ORDER BY count(departmentID) LIMIT 1;
```

## 229. train-324e9c81acbac1d0

Source: mp3_sql/data/train_memory.jsonl line 229

What is the name of the staff that is in charge of the attraction named "US museum"?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Staff.Name
FROM Staff
JOIN Tourist_Attractions ON Staff.Tourist_Attraction_ID = Tourist_Attractions.Tourist_Attraction_ID
JOIN Tourist_Attractions ON Tourist_Attractions.Attraction_Type_Code = 'Museum' AND Tourist_Attractions.Location_ID = 'US' AND Tourist_Attractions.Name = 'US museum'
WHERE Tourist_Attractions.Tourist_Attraction_ID = 'Museum_ID' AND Tourist_Attractions.Location_ID = 'US';
```

Reference:
```sql
SELECT T1.Name FROM STAFF AS T1 JOIN TOURIST_ATTRACTIONS AS T2 ON T1.Tourist_Attraction_ID  =  T2.Tourist_Attraction_ID WHERE T2.Name  =  "US museum"
```

## 230. train-b4958bae498f8b7e

Source: mp3_sql/data/train_memory.jsonl line 230

How many states have a college with more students than average?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS num_states
FROM College
WHERE enr > (SELECT AVG(enr) FROM College);
```

Reference:
```sql
SELECT count(DISTINCT state) FROM college WHERE enr  >  (SELECT avg(enr) FROM college)
```

## 231. train-e3a2b59e6efebdf8

Source: mp3_sql/data/train_memory.jsonl line 231

How many professors attained either Ph.D. or Masters degrees?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT COUNT(*) AS COUNT
FROM ENROLL
JOIN PROFESSOR ON ENROLL.ENROLL_GRADE = PROFESSOR.PROF_HIGH_DEGREE
WHERE PROFESSOR.PROF_HIGH_DEGREE IN ('Ph.D.', 'Masters');
```

Reference:
```sql
SELECT count(*) FROM professor WHERE prof_high_degree  =  'Ph.D.' OR prof_high_degree  =  'MA'
```

## 232. train-29c5d9be52ea3ae5

Source: mp3_sql/data/train_memory.jsonl line 232

List the type of bed and name of all traditional rooms.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Rooms.bedType, Rooms.roomName
FROM Reservations
JOIN Rooms ON Reservations.Room = Rooms.RoomId
WHERE Rooms.bedType = 'Traditional';
```

Reference:
```sql
SELECT roomName ,  bedType FROM Rooms WHERE decor = "traditional";
```

## 233. train-4133b076bc478ebc

Source: mp3_sql/data/train_memory.jsonl line 233

What are the staff roles of the staff who

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Staff_Roles.role_code FROM Staff_Roles, Projects, Project_Outcomes, Research_Outcomes, Research_Staff, Staff_Roles, Projects, Project_Outcomes, Research_Outcomes, Research_Staff, Staff_Roles
WHERE Projects.project_id = Research_Staff.project_id
  AND Projects.project_id = Staff_Roles.project_id
  AND Project_Outcomes.outcome_code = Research_Staff.outcome_code
  AND Project_Outcomes.outcome_code = Staff_Roles.outcome_code
  AND Staff_Roles.role_code = Research_Staff.role_code;
```

Reference:
```sql
SELECT role_code FROM Project_Staff WHERE date_from  >  '2003-04-19 15:06:20' AND date_to  <  '2016-03-15 00:33:18'
```

## 234. train-d170ee753d328b28

Source: mp3_sql/data/train_memory.jsonl line 234

Show the most common country across members.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Country, COUNT(*) AS count
FROM member
GROUP BY Country
ORDER BY count DESC
LIMIT 1;
```

Reference:
```sql
SELECT Country FROM member GROUP BY Country ORDER BY COUNT(*) DESC LIMIT 1
```

## 235. train-316feb5165ca7f23

Source: mp3_sql/data/train_memory.jsonl line 235

Find the names of courses that have either 3 credits or 1 credit but 4 hours.

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT C.CName
FROM Course C
WHERE C.Credits IN (3, 1) AND C.Hours = '4';
```

Reference:
```sql
SELECT CName FROM COURSE WHERE Credits  =  3 UNION SELECT CName FROM COURSE WHERE Credits  =  1 AND Hours  =  4
```

## 236. train-55085340082f3d41

Source: mp3_sql/data/train_memory.jsonl line 236

Show names of cities and names of counties they are in.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT city.Name, county_public_safety.Name
FROM city
JOIN county_public_safety ON city.County_ID = county_public_safety.County_ID;
```

Reference:
```sql
SELECT T1.Name ,  T2.Name FROM city AS T1 JOIN county_public_safety AS T2 ON T1.County_ID  =  T2.County_ID
```

## 237. train-77c5e9d8a42ed457

Source: mp3_sql/data/train_memory.jsonl line 237

Find the first names of all the teachers that teach in classroom 110.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT FirstName
FROM teachers
WHERE Classroom = 110;
```

Reference:
```sql
SELECT firstname FROM teachers WHERE classroom  =  110
```

## 238. train-cbaa2b8fac6c40fb

Source: mp3_sql/data/train_memory.jsonl line 238

Show the city and the number of branches opened before 2010 for each city.

Structural comparison: JOIN: 2 -> 0; DISTINCT: 1 -> 0

Draft:
```sql
SELECT City, COUNT(DISTINCT Branch_ID) AS Number_of_branches
FROM branch
JOIN membership_register_branch ON branch.Branch_ID = membership_register_branch.Branch_ID
JOIN member ON membership_register_branch.Member_ID = member.Member_ID
WHERE Register_Year < '2010'
GROUP BY City;
```

Reference:
```sql
SELECT city ,  count(*) FROM branch WHERE open_year  <  2010 GROUP BY city
```

## 239. train-928911d7af2b12d6

Source: mp3_sql/data/train_memory.jsonl line 239

Show theme and year for all exhibitions with ticket prices lower than 15.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT exhibition.Theme, exhibition.Year
FROM exhibition
WHERE exhibition.Ticket_Price < 15;
```

Reference:
```sql
SELECT theme ,  YEAR FROM exhibition WHERE ticket_price  <  15
```

## 240. train-4e6cbf10d5f51acc

Source: mp3_sql/data/train_memory.jsonl line 240

Return the name of the characteristic that is most common across all products.

Structural comparison: Aggregates: [] -> ['count']

Draft:
```sql
SELECT Characteristics.characteristic_name
FROM Characteristics
JOIN Product_Characteristics ON Characteristics.characteristic_id = Product_Characteristics.characteristic_id
JOIN Products ON Product_Characteristics.product_id = Products.product_id
GROUP BY Characteristics.characteristic_id
ORDER BY Product_Characteristics.product_characteristic_value DESC
LIMIT 1;
```

Reference:
```sql
SELECT t3.characteristic_name FROM products AS t1 JOIN product_characteristics AS t2 ON t1.product_id  =  t2.product_id JOIN CHARACTERISTICS AS t3 ON t2.characteristic_id  =  t3.characteristic_id GROUP BY t3.characteristic_name ORDER BY count(*) DESC LIMIT 1
```

## 241. train-4fe40b39a226894f

Source: mp3_sql/data/train_memory.jsonl line 241

How many proteins are associated with an institution founded after 1880 or an institution with type "Private"?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(protein.protein_name) 
FROM protein 
WHERE protein.Institution_id IN (
    SELECT Institution_id 
    FROM Institution 
    WHERE Founded >= 1880 OR Type = 'Private'
);
```

Reference:
```sql
SELECT count(*) FROM institution AS T1 JOIN protein AS T2 ON T1.institution_id  =  T2.institution_id WHERE T1.founded  >  1880 OR T1.type  =  'Private'
```

## 242. train-faf60d3f16a454ab

Source: mp3_sql/data/train_memory.jsonl line 242

What are the heights of perpetrators in descending order of the number of people they injured?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT p.Height, p.People_ID, p.People_ID, p.People_ID, p.People_ID
FROM people p
JOIN perpetrator perpetrator ON p.People_ID = perpetrator.People_ID
ORDER BY perpetrator.Injured DESC
```

Reference:
```sql
SELECT T1.Height FROM people AS T1 JOIN perpetrator AS T2 ON T1.People_ID  =  T2.People_ID ORDER BY T2.Injured DESC
```

## 243. train-70503776dbfcce79

Source: mp3_sql/data/train_memory.jsonl line 243

What degrees were conferred in San Francisco State University in the year 2001?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT degrees.Degrees
FROM degrees
JOIN campuses ON degrees.Campus = campuses.Id
WHERE campuses.Location = 'San Francisco State University' AND degrees.Year = 2001;
```

Reference:
```sql
SELECT degrees FROM campuses AS T1 JOIN degrees AS T2 ON t1.id  =  t2.campus WHERE t1.campus  =  "San Francisco State University" AND t2.year  =  2001
```

## 244. train-39ec6ab43adf3d9d

Source: mp3_sql/data/train_memory.jsonl line 244

List the ids, names and market shares of all browsers.

Structural comparison: JOIN: 2 -> 0; Negation: 1 -> 0

Draft:
```sql
SELECT Web_client_accelerator.id, Web_client_accelerator.name, accelerator_compatible_browser.browser_id
FROM Web_client_accelerator
JOIN accelerator_compatible_browser ON Web_client_accelerator.id = accelerator_compatible_browser.accelerator_id
JOIN browser ON accelerator_compatible_browser.browser_id = browser.id
WHERE browser.id IS NOT NULL;
```

Reference:
```sql
SELECT id ,  name ,  market_share FROM browser
```

## 245. train-8b6f0263e1c272ab

Source: mp3_sql/data/train_memory.jsonl line 245

Show the countries that have managers of age above 50 or below 46.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT manager.Country
FROM manager
JOIN railway_manage ON manager.Manager_ID = railway_manage.Manager_ID
WHERE manager.Age > 50 OR manager.Age < 46;
```

Reference:
```sql
SELECT Country FROM manager WHERE Age  >  50 OR Age  <  46
```

## 246. train-99151caed2dfcd8c

Source: mp3_sql/data/train_memory.jsonl line 246

What are the sale details and dates of transactions with amount smaller than 3000?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Sales.sales_details, Transactions.date_of_transaction
FROM Sales
JOIN Transactions ON Sales.sales_transaction_id = Transactions.transaction_id
WHERE Transactions.amount_of_transaction < 3000;
```

Reference:
```sql
SELECT T1.sales_details ,  T2.date_of_transaction FROM SALES AS T1 JOIN TRANSACTIONS AS T2 ON T1.sales_transaction_id  =  T2.transaction_id WHERE T2.amount_of_transaction  <  3000
```

## 247. train-48b9697eac27c64b

Source: mp3_sql/data/train_memory.jsonl line 247

Show each school name, its budgeted amount, and invested amount in year 2002 or after.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT School.School_name, School.Enrollment, School.Budgeted, School.Invested
FROM School
JOIN budget ON School.School_id = budget.School_id
WHERE Year = 2002 OR Year > 2002;
```

Reference:
```sql
SELECT T2.school_name ,  T1.budgeted ,  T1.invested FROM budget AS T1 JOIN school AS T2 ON T1.school_id  =  T2.school_id WHERE T1.year  >=  2002
```

## 248. train-c8785baa72901849

Source: mp3_sql/data/train_memory.jsonl line 248

Return the total number of deaths and total damange in millions for storms that had a max speed greater than the average.

Structural comparison: Aggregates: ['AVG'] -> ['sum', 'sum', 'avg']

Draft:
```sql
SELECT 
    storm.Number_Deaths,
    storm.Damage_millions_USD
FROM 
    storm
WHERE 
    storm.Max_speed > (
        SELECT 
            AVG(storm.Max_speed)
        FROM 
            storm
    );
```

Reference:
```sql
SELECT sum(number_deaths) ,  sum(damage_millions_USD) FROM storm WHERE max_speed  >  (SELECT avg(max_speed) FROM storm)
```

## 249. train-da560b6b7a0924aa

Source: mp3_sql/data/train_memory.jsonl line 249

What are the songs in volumes that have resulted in a nomination at music festivals?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT volume.Song
FROM volume
JOIN artist ON volume.Artist_ID = artist.Artist_ID
JOIN music_festival ON volume.Volume_ID = music_festival.Volume_ID
WHERE music_festival.Result = 'Nomination';
```

Reference:
```sql
SELECT T2.Song FROM music_festival AS T1 JOIN volume AS T2 ON T1.Volume  =  T2.Volume_ID WHERE T1.Result  =  "Nominated"
```

## 250. train-358e429f432636c5

Source: mp3_sql/data/train_memory.jsonl line 250

Show each state and the number of addresses in each state.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT state_province_county, COUNT(*) AS count_of_addresses
FROM Addresses
GROUP BY state_province_county;
```

Reference:
```sql
SELECT state_province_county ,  count(*) FROM addresses GROUP BY state_province_county
```

## 251. train-09a4618c8853a8ba

Source: mp3_sql/data/train_memory.jsonl line 251

What are the invoice dates for customers with the first name Astrid and the last name Gruber?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Invoice.InvoiceDate
FROM Customer
JOIN Invoice ON Customer.CustomerId = Invoice.CustomerId
WHERE Customer.FirstName = 'Astrid' AND Customer.LastName = 'Gruber';
```

Reference:
```sql
SELECT T2.InvoiceDate FROM CUSTOMER AS T1 JOIN INVOICE AS T2 ON T1.CustomerId  =  T2.CustomerId WHERE T1.FirstName  =  "Astrid" AND LastName  =  "Gruber"
```

## 252. train-cf75d135a3688131

Source: mp3_sql/data/train_memory.jsonl line 252

What are the names of the songs that do not have back vocals?

Structural comparison: JOIN: 0 -> 2; DISTINCT: 0 -> 1; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Songs.Title
FROM Songs
WHERE Songs.SongId NOT IN (
    SELECT SongId
    FROM Performance
    WHERE Performance.StagePosition = 'Vocal' OR Performance.StagePosition = 'BackVocal'
);
```

Reference:
```sql
SELECT DISTINCT title FROM vocals AS t1 JOIN songs AS t2 ON t1.songid  =  t2.songid EXCEPT SELECT t2.title FROM vocals AS t1 JOIN songs AS t2 ON t1.songid  =  t2.songid WHERE TYPE  =  "back"
```

## 253. train-07993568fbe5b953

Source: mp3_sql/data/train_memory.jsonl line 253

Find the match ids of the cities that hosted competition "1994 FIFA World Cup qualification"?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT hosting_city.Match_ID
FROM hosting_city
JOIN city ON hosting_city.Host_City = city.City_ID
WHERE competition = '1994 FIFA World Cup qualification';
```

Reference:
```sql
SELECT match_id FROM MATCH WHERE competition = "1994 FIFA World Cup qualification"
```

## 254. train-0925fe4cf4f4fdeb

Source: mp3_sql/data/train_memory.jsonl line 254

Who is the person that has no friend?

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT Person.name
FROM Person
WHERE Person.friend IS NULL;
```

Reference:
```sql
SELECT name FROM person EXCEPT SELECT name FROM PersonFriend
```

## 255. train-8e1132777142ccb6

Source: mp3_sql/data/train_memory.jsonl line 255

Show the fleet series of the aircrafts flied by pilots younger than 34

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT aircraft.Fleet_Series
FROM pilot_record
JOIN aircraft ON pilot_record.Aircraft_ID = aircraft.Aircraft_ID
WHERE pilot_record.Pilot_ID IN (
    SELECT Pilot_ID
    FROM pilot
    WHERE Age < 34
);
```

Reference:
```sql
SELECT T2.Fleet_Series FROM pilot_record AS T1 JOIN aircraft AS T2 ON T1.Aircraft_ID  =  T2.Aircraft_ID JOIN pilot AS T3 ON T1.Pilot_ID  =  T3.Pilot_ID WHERE T3.Age  <  34
```

## 256. train-3bfff205529365be

Source: mp3_sql/data/train_memory.jsonl line 256

For which countries are there more than four distinct addresses listed?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT country
FROM Customers
WHERE country IN (
    SELECT country
    FROM Customers
    GROUP BY country
    HAVING COUNT(*) > 4
);
```

Reference:
```sql
SELECT country FROM addresses GROUP BY country HAVING count(address_id)  >  4
```

## 257. train-eec0bbe7c4f0049f

Source: mp3_sql/data/train_memory.jsonl line 257

Show the names and genders of players with a coach starting after 2011.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT p.Player_name, p.Gender
FROM player p
JOIN coach c ON p.Player_ID = c.Coach_ID
WHERE c.Club_ID = club.Club_ID
  AND c.Rank >= 2011;
```

Reference:
```sql
SELECT T3.Player_name ,  T3.gender FROM player_coach AS T1 JOIN coach AS T2 ON T1.Coach_ID  =  T2.Coach_ID JOIN player AS T3 ON T1.Player_ID  =  T3.Player_ID WHERE T1.Starting_year  >  2011
```

## 258. train-169abfa716d27747

Source: mp3_sql/data/train_memory.jsonl line 258

What are the ranks of captains that are both in the Cutter and Armed schooner classes?

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT captain.Rank
FROM captain
JOIN Ship ON captain.Ship_ID = Ship.Ship_ID
WHERE Ship.Class IN ('Cutter', 'Armed schooner');
```

Reference:
```sql
SELECT rank FROM captain WHERE CLASS  =  'Cutter' INTERSECT SELECT rank FROM captain WHERE CLASS  =  'Armed schooner'
```

## 259. train-8964ab3c73db6693

Source: mp3_sql/data/train_memory.jsonl line 259

Find the distinct names of all races held between 2014 and 2017?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT name
FROM races
WHERE year BETWEEN 2014 AND 2017;
```

Reference:
```sql
SELECT DISTINCT name FROM races WHERE YEAR BETWEEN 2014 AND 2017
```

## 260. train-881d508177db5070

Source: mp3_sql/data/train_memory.jsonl line 260

What is the minimum snatch score?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT MIN(Snatch) FROM body_builder;
```

Reference:
```sql
SELECT min(snatch) FROM body_builder
```

## 261. train-afdfe51cb5e4e010

Source: mp3_sql/data/train_memory.jsonl line 261

Show the names of journalists that have reported more than one event.

Structural comparison: JOIN: 1 -> 2; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT journalist.Name
FROM journalist
JOIN news_report ON journalist.journalist_ID = news_report.journalist_ID
WHERE news_report.Event_ID IN (SELECT Event_ID FROM event WHERE event.Event_Attendance > 0);
```

Reference:
```sql
SELECT T3.Name FROM news_report AS T1 JOIN event AS T2 ON T1.Event_ID  =  T2.Event_ID JOIN journalist AS T3 ON T1.journalist_ID  =  T3.journalist_ID GROUP BY T3.Name HAVING COUNT(*)  >  1
```

## 262. train-cc18390be39fafc2

Source: mp3_sql/data/train_memory.jsonl line 262

What is the total access count of documents that are of the most common document type?

Structural comparison: GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['SUM'] -> ['sum', 'count']

Draft:
```sql
SELECT SUM(DOCUMENTS.access_count) AS total_access_count
FROM Documents
WHERE Documents.document_type_code = (
    SELECT document_type_code
    FROM Document_Structures
    WHERE Document_Structures.parent_document_structure_code = (
        SELECT document_structure_code
        FROM Document_Structures
        WHERE Document_Structures.document_structure_code = (
            SELECT document_structure_code
            FROM Document_Structures
            WHERE Document_Structures.document_structure_code = (
                SELECT document_structure_code
                FROM Document_Structures
                WHERE Document_Structures.document_structure_code = (
                    SELECT document_structure_code
                    FROM Document_Structures
                    WHERE Document_Structures.document_structure_code = (
                        SELECT document_structure_code
                        FROM Document_Structures
                        WHERE Document_Structures.document_structure_code = (
                            SELECT document_structure_code
                            FROM Document_Structures
                            WHERE Document_Structures.document_structure_code = (
                                SELECT document_structure_code
                                FROM Document_Structures
                                WHERE Document_Structures.document_structure_code = (
                                    SELECT document_structure_code
                                    FROM Document_Structures
                                    WHERE Document_Structures.document_structure_code = (
                                        SELECT document_structure_code
                                        FROM Document_Structures
                                        WHERE Document_Structures.document_structure_code = (
                                            SELECT document_structure_code
                                            FROM Document_Structures
                                            WHERE Document_Structures.document_structure_code = (
                                                SELECT document_structure_code
                                                FROM Document_Structures
                                                WHERE Document_Structures.document_structure_code = (
                                                    SELECT document_structure_code
                                                    FROM Document_Structures
                                                    WHERE Document_Structures.document_structure_code = (
                                                        SELECT document_structure_code
                                                        FROM Document_Structures
                                                        WHERE Document_Structures.document_structure_code = (
                                                            SELECT document_structure_code
                                                            FROM Document_Structures
                                                            WHERE Document_Structures.document_structure_code = (
                                                                SELECT document_structure_code
                                                                FROM Document_Structures
                                                                WHERE Document_Structures.document_structure_code = (
                                                                    SELECT document_structure_code
```

Reference:
```sql
SELECT sum(access_count) FROM documents GROUP BY document_type_code ORDER BY count(*) DESC LIMIT 1
```

## 263. train-1ed30a83b04905bd

Source: mp3_sql/data/train_memory.jsonl line 263

Find the order id and customer id associated with the oldest order.

Structural comparison: JOIN: 1 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MIN'] -> []

Draft:
```sql
SELECT Orders.order_id, Customers.customer_id
FROM Orders
JOIN Customers ON Orders.customer_id = Customers.customer_id
WHERE Orders.date_order_placed IS NULL OR Orders.date_order_placed < (SELECT MIN(date_order_placed) FROM Orders);
```

Reference:
```sql
SELECT order_id ,  customer_id FROM orders ORDER BY date_order_placed LIMIT 1
```

## 264. train-8f3cdc816448c5b7

Source: mp3_sql/data/train_memory.jsonl line 264

What is the rank, company, and market value of every comapny in the banking industry ordered by sales and profits?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT company.Rank, company.Company, company.Market_Value
FROM company
JOIN station_company ON company.Company_ID = station_company.Company_ID
WHERE Main_Industry = 'Banking'
ORDER BY Sales_billion DESC, Profits_billion DESC;
```

Reference:
```sql
SELECT rank ,  company ,  market_value FROM company WHERE main_industry  =  'Banking' ORDER BY sales_billion ,  profits_billion
```

## 265. train-3ec28d0bfa71cb04

Source: mp3_sql/data/train_memory.jsonl line 265

Show all the Store_Name of drama workshop groups.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Drama_Workshop_Groups.Store_Name
FROM Drama_Workshop_Groups;
```

Reference:
```sql
SELECT Store_Name FROM Drama_Workshop_Groups
```

## 266. train-861897e88cd4c97b

Source: mp3_sql/data/train_memory.jsonl line 266

Show the names of people, and dates and venues of debates they are on the negative side, ordered in ascending alphabetical order of name.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT people.Name, debate.Date, debate.Venue
FROM people
JOIN debate_people ON people.People_ID = debate_people.People_ID
WHERE debate_people.If_Affirmative_Win = FALSE
ORDER BY people.Name ASC;
```

Reference:
```sql
SELECT T3.Name ,  T2.Date ,  T2.Venue FROM debate_people AS T1 JOIN debate AS T2 ON T1.Debate_ID  =  T2.Debate_ID JOIN people AS T3 ON T1.Negative  =  T3.People_ID ORDER BY T3.Name ASC
```

## 267. train-619fd1d8adceb63c

Source: mp3_sql/data/train_memory.jsonl line 267

How many climbers are from each country?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Country, COUNT(*) AS Count
FROM climber
JOIN mountain ON climber.Mountain_ID = mountain.Mountain_ID
GROUP BY Country;
```

Reference:
```sql
SELECT Country ,  COUNT(*) FROM climber GROUP BY Country
```

## 268. train-e43c305019b23674

Source: mp3_sql/data/train_memory.jsonl line 268

What are the nicknames of schools whose division is not 1?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT school_details.Nickname
FROM school_details
WHERE school_details.Division != '1';
```

Reference:
```sql
SELECT Nickname FROM school_details WHERE Division != "Division 1"
```

## 269. train-d40006af9b588faa

Source: mp3_sql/data/train_memory.jsonl line 269

What is the total point count of the youngest gymnast?

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MIN'] -> []

Draft:
```sql
SELECT gymnast.Total_Points
FROM gymnast
JOIN people ON gymnast.Gymnast_ID = people.People_ID
WHERE gymnast.Age = (SELECT MIN(Age) FROM people);
```

Reference:
```sql
SELECT T1.Total_Points FROM gymnast AS T1 JOIN people AS T2 ON T1.Gymnast_ID  =  T2.People_ID ORDER BY T2.Age ASC LIMIT 1
```

## 270. train-ba99b305dde8c8a9

Source: mp3_sql/data/train_memory.jsonl line 270

find the total market rate of the furnitures that have the top 2 market shares.

Structural comparison: JOIN: 1 -> 0; Negation: 1 -> 0

Draft:
```sql
SELECT SUM(furniture_manufacte.Price_in_Dollar) AS Total_Market_Rate
FROM furniture_manufacte
JOIN furniture ON furniture_manufacte.Furniture_ID = furniture.Furniture_ID
WHERE furniture_manufacte.Price_in_Dollar IS NOT NULL
ORDER BY furniture_manufacte.Price_in_Dollar DESC
LIMIT 2;
```

Reference:
```sql
SELECT sum(market_rate) FROM furniture ORDER BY market_rate DESC LIMIT 2
```

## 271. train-cbc4944e4d671156

Source: mp3_sql/data/train_memory.jsonl line 271

How many assets does each third party company supply? List the count and the company id.

Structural comparison: JOIN: 3 -> 1; DISTINCT: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT third_party_company_id), third_party_company_id
FROM Parts
JOIN Asset_Parts ON Parts.part_id = Asset_Parts.part_id
JOIN Maintenance_Engineers ON Asset_Parts.asset_id = Maintenance_Engineers.engineer_id
JOIN Third_Party_Companies ON Maintenance_Engineers.company_id = Third_Party_Companies.company_id
GROUP BY third_party_company_id;
```

Reference:
```sql
SELECT count(*) ,  T1.company_id FROM Third_Party_Companies AS T1 JOIN Assets AS T2 ON T1.company_id  =  T2.supplier_company_id GROUP BY T1.company_id
```

## 272. train-76c2580faa20ec97

Source: mp3_sql/data/train_memory.jsonl line 272

Which customers have an insurance policy with the type code "Deputy"? Give me the customer details.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Customers.Customer_Details
FROM Customers
JOIN Policies ON Customers.Customer_ID = Policies.Customer_ID
WHERE Policies.Policy_Type_Code = 'Deputy';
```

Reference:
```sql
SELECT DISTINCT t2.customer_details FROM policies AS t1 JOIN customers AS t2 ON t1.customer_id  =  t2.customer_id WHERE t1.policy_type_code  =  "Deputy"
```

## 273. train-49d202621626b5cc

Source: mp3_sql/data/train_memory.jsonl line 273

Show the customer ids and firstname without a credit card.

Structural comparison: JOIN: 0 -> 1; Set operations: 0 -> 1; Negation: 6 -> 0

Draft:
```sql
SELECT Customers.customer_id, Customers.customer_first_name
FROM Customers
WHERE Customers.customer_id NOT IN (
    SELECT Customers_Cards.customer_id
    FROM Customers_Cards
    WHERE Customers_Cards.card_number IS NULL
    OR Customers_Cards.card_number IS NOT NULL
    AND Customers_Cards.card_type_code IS NULL
    OR Customers_Cards.card_type_code IS NOT NULL
    AND Customers_Cards.card_number IS NOT NULL
    AND Customers_Cards.transaction_type IS NOT NULL
    AND Customers_Cards.transaction_date IS NOT NULL
);
```

Reference:
```sql
SELECT customer_id ,  customer_first_name FROM Customers EXCEPT SELECT T1.customer_id ,  T2.customer_first_name FROM Customers_cards AS T1 JOIN Customers AS T2 ON T1.customer_id  =  T2.customer_id WHERE card_type_code  =  "Credit"
```

## 274. train-2b2d8de5d11c7a3d

Source: mp3_sql/data/train_memory.jsonl line 274

How many distinct incident type codes are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT Ref_Incident_Type.incident_type_code)
FROM Ref_Incident_Type;
```

Reference:
```sql
SELECT count(DISTINCT incident_type_code) FROM Behavior_Incident
```

## 275. train-edeea65f52253d9f

Source: mp3_sql/data/train_memory.jsonl line 275

Return the average, maximum, and total revenues across all manufacturers.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(Manufacturers.Revenue), MAX(Manufacturers.Revenue), SUM(Manufacturers.Revenue) AS TotalRevenues
FROM Manufacturers;
```

Reference:
```sql
SELECT avg(revenue) ,  max(revenue) ,  sum(revenue) FROM manufacturers
```

## 276. train-a2fb7de42b335e1d

Source: mp3_sql/data/train_memory.jsonl line 276

For each delegate, find the names of the party they are part of.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Party, First_Elected
FROM election
JOIN party ON election.District = party.Party_ID;
```

Reference:
```sql
SELECT T1.Delegate ,  T2.Party FROM election AS T1 JOIN party AS T2 ON T1.Party  =  T2.Party_ID
```

## 277. train-8fb59dc7b454a3db

Source: mp3_sql/data/train_memory.jsonl line 277

Find the state, account type, and credit score of the customer whose number of loan is 0.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT customer.cust_name, customer.acc_type, customer.credit_score
FROM customer
WHERE customer.no_of_loans = 0;
```

Reference:
```sql
SELECT state ,  acc_type ,  credit_score FROM customer WHERE no_of_loans  =  0
```

## 278. train-0ab49b0d26de32e6

Source: mp3_sql/data/train_memory.jsonl line 278

Find the purchase time, age and address of each member, and show the results in the order of purchase time.

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT member.Member_ID, member.Name, member.Age, member.Address
FROM member
JOIN happy_hour_member ON member.Member_ID = happy_hour_member.HH_ID
JOIN happy_hour ON happy_hour.HH_ID = happy_hour_member.HH_ID
ORDER BY happy_hour.Time_of_purchase;
```

Reference:
```sql
SELECT Time_of_purchase ,  age ,  address FROM member ORDER BY Time_of_purchase
```

## 279. train-c4489e86b3c74e1d

Source: mp3_sql/data/train_memory.jsonl line 279

How many aircrafts are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM airport_aircraft;
```

Reference:
```sql
SELECT count(*) FROM aircraft
```

## 280. train-e56818434803031e

Source: mp3_sql/data/train_memory.jsonl line 280

Show the minister who took office after 1961 or before 1959.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT party.Minister
FROM party
JOIN member ON party.Member_ID = member.Member_ID
WHERE party.In_office = 'Yes' AND party.Took_office = 'Yes'
OR party.In_office = 'No' AND party.Took_office = 'No';
```

Reference:
```sql
SELECT minister FROM party WHERE took_office  >  1961 OR took_office  <  1959
```

## 281. train-f4044a013c383be6

Source: mp3_sql/data/train_memory.jsonl line 281

Show the names of customers who have the most mailshots.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
JOIN Mailshot_Customers ON Customers.customer_id = Mailshot_Customers.customer_id
JOIN Mailshot_Campaigns ON Mailshot_Customers.mailshot_id = Mailshot_Campaigns.mailshot_id
GROUP BY Customers.customer_name
ORDER BY COUNT(Mailshot_Customers.outcome_code) DESC
LIMIT 1;
```

Reference:
```sql
SELECT T2.customer_name FROM mailshot_customers AS T1 JOIN customers AS T2 ON T1.customer_id  =  T2.customer_id GROUP BY T1.customer_id ORDER BY count(*) DESC LIMIT 1
```

## 282. train-b1e61f9b87c40cf5

Source: mp3_sql/data/train_memory.jsonl line 282

What is the status of the city that has hosted the most competitions?

Structural comparison: JOIN: 2 -> 1; GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> ['COUNT']

Draft:
```sql
SELECT city.Status
FROM city
JOIN competition_record ON city.City_ID = competition_record.Host_city_ID
JOIN farm_competition ON competition_record.Competition_ID = farm_competition.Competition_ID
WHERE farm_competition.Year = (SELECT MAX(year) FROM farm_competition)
```

Reference:
```sql
SELECT T1.Status FROM city AS T1 JOIN farm_competition AS T2 ON T1.City_ID  =  T2.Host_city_ID GROUP BY T2.Host_city_ID ORDER BY COUNT(*) DESC LIMIT 1
```

## 283. train-aa4b644a869ad5cf

Source: mp3_sql/data/train_memory.jsonl line 283

Find the names of stadiums that some Australian swimmers have been to.

Structural comparison: JOIN: 2 -> 3

Draft:
```sql
SELECT stadium.name
FROM stadium
JOIN record ON stadium.ID = record.Stadium_ID
JOIN swimmer ON record.Swimmer_ID = swimmer.ID
WHERE swimmer.Nationality = 'Australia';
```

Reference:
```sql
SELECT t4.name FROM swimmer AS t1 JOIN record AS t2 ON t1.id  =  t2.swimmer_id JOIN event AS t3 ON t2.event_id  =  t3.id JOIN stadium AS t4 ON t4.id  =  t3.stadium_id WHERE t1.nationality  =  'Australia'
```

## 284. train-21ae57bccb661a68

Source: mp3_sql/data/train_memory.jsonl line 284

How many different services are provided by all stations?

Structural comparison: JOIN: 4 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT (train.services)) AS different_services
FROM train
JOIN station ON train.origin = station.id
JOIN station ON train.destination = station.id
JOIN station ON train.time = station.day_of_week
JOIN station ON train.interval = station.weekly_weather_id;
```

Reference:
```sql
SELECT count(DISTINCT services) FROM station
```

## 285. train-0b49f517d0d56466

Source: mp3_sql/data/train_memory.jsonl line 285

Who are the advisors for students that live in a city with city code "BAL"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Student.StuID, Advisor
FROM Student
WHERE city_code = 'BAL';
```

Reference:
```sql
SELECT Advisor FROM STUDENT WHERE city_code  =  "BAL"
```

## 286. train-81eb0740f043ebe5

Source: mp3_sql/data/train_memory.jsonl line 286

What are the id and name of the stadium where the most injury accidents happened?

Structural comparison: JOIN: 1 -> 2; GROUP BY: 0 -> 1; Aggregates: ['MAX'] -> ['count']

Draft:
```sql
SELECT game.id, game.name
FROM game
JOIN injury_accident ON game.id = injury_accident.game_id
WHERE injury_accident.Number_of_matches = (SELECT MAX(Number_of_matches) FROM injury_accident)
ORDER BY injury_accident.Number_of_matches DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.id ,  T1.name FROM stadium AS T1 JOIN game AS T2 ON T1.id  =  T2.stadium_id JOIN injury_accident AS T3 ON T2.id  =  T3.game_id GROUP BY T1.id ORDER BY count(*) DESC LIMIT 1
```

## 287. train-5d25a4ac6a798445

Source: mp3_sql/data/train_memory.jsonl line 287

Find the name and email for the users who have more than one follower.

Structural comparison: JOIN: 0 -> 1; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT name, email
FROM user_profiles
WHERE followers > 1;
```

Reference:
```sql
SELECT T1.name ,  T1.email FROM user_profiles AS T1 JOIN follows AS T2 ON T1.uid  =  T2.f1 GROUP BY T2.f1 HAVING count(*)  >  1
```

## 288. train-ef02690e86595524

Source: mp3_sql/data/train_memory.jsonl line 288

What are the names of all playlists that have more than 100 tracks?

Structural comparison: JOIN: 4 -> 1; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT playlists.name
FROM playlists
WHERE playlists.playlist_id IN (
    SELECT playlist_id
    FROM playlist_tracks
    JOIN tracks ON playlist_tracks.track_id = tracks.id
    JOIN albums ON tracks.album_id = albums.id
    JOIN genres ON tracks.genre_id = genres.id
    JOIN media_types ON tracks.media_type_id = media_types.id
    WHERE tracks.milliseconds > 1000000
);
```

Reference:
```sql
SELECT T2.name FROM playlist_tracks AS T1 JOIN playlists AS T2 ON T2.id = T1.playlist_id GROUP BY T1.playlist_id HAVING count(T1.track_id)  >  100;
```

## 289. train-e5a6fd71232381be

Source: mp3_sql/data/train_memory.jsonl line 289

Show the name of the shop that has the most kind of devices in stock.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT shop.Shop_Name
FROM shop
JOIN stock ON shop.Shop_ID = stock.Shop_ID
JOIN device ON stock.Device_ID = device.Device_ID
GROUP BY shop.Shop_Name
ORDER BY COUNT(device.Device_ID) DESC
LIMIT 1;
```

Reference:
```sql
SELECT T2.Shop_Name FROM stock AS T1 JOIN shop AS T2 ON T1.Shop_ID  =  T2.Shop_ID GROUP BY T1.Shop_ID ORDER BY COUNT(*) DESC LIMIT 1
```

## 290. train-7ac4d61a515d43e5

Source: mp3_sql/data/train_memory.jsonl line 290

What are the first name, last name, and phone number of all the female faculty members?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT F.Fname, F.Lname, F.Phone
FROM Faculty F
WHERE F.Sex = 'F';
```

Reference:
```sql
SELECT Fname ,  Lname ,  phone FROM Faculty WHERE Sex  =  'F'
```

## 291. train-5af09494793f49cc

Source: mp3_sql/data/train_memory.jsonl line 291

How many customers are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS customers
FROM Customers;
```

Reference:
```sql
SELECT count(*) FROM Customers;
```

## 292. train-26d2fe0f0d613b71

Source: mp3_sql/data/train_memory.jsonl line 292

What is the number of distinct cities the stations are located at?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT city) AS distinct_cities
FROM station;
```

Reference:
```sql
SELECT count(DISTINCT city) FROM station
```

## 293. train-64c9e129f06c583c

Source: mp3_sql/data/train_memory.jsonl line 293

Find all the product whose name contains the word "Scanner".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT product.product_name
FROM product
WHERE product.product_name LIKE '%Scanner%';
```

Reference:
```sql
SELECT product FROM product WHERE product LIKE "%Scanner%"
```

## 294. train-d206659dcceba636

Source: mp3_sql/data/train_memory.jsonl line 294

What is the receipt date of the document with id 3?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT receipt_date
FROM Documents
WHERE document_id = 3;
```

Reference:
```sql
SELECT receipt_date FROM Documents WHERE document_id = 3;
```

## 295. train-a658c686f85c064f

Source: mp3_sql/data/train_memory.jsonl line 295

Which events id does not have any participant with detail 'Kenyatta Kuhn'?

Structural comparison: JOIN: 0 -> 1; Set operations: 0 -> 1

Draft:
```sql
SELECT Event_ID
FROM Events
WHERE Event_Details LIKE '%Kenyatta Kuhn%';
```

Reference:
```sql
SELECT event_id FROM EVENTS EXCEPT SELECT T1.event_id FROM Participants_in_Events AS T1 JOIN Participants AS T2 ON T1.Participant_ID  =  T2.Participant_ID WHERE Participant_Details  =  'Kenyatta Kuhn'
```

## 296. train-478a113b45630b36

Source: mp3_sql/data/train_memory.jsonl line 296

Who are all the directors?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT film.Director FROM film;
```

Reference:
```sql
SELECT DISTINCT directed_by FROM film
```

## 297. train-7aeb06366e005666

Source: mp3_sql/data/train_memory.jsonl line 297

Compute the total amount of settlement across all the settlements.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT SUM(Payments.Amount_Payment) AS total_amount
FROM Payments
JOIN Settlements ON Payments.Settlement_ID = Settlements.Settlement_ID
```

Reference:
```sql
SELECT sum(Amount_Settled) FROM Settlements
```

## 298. train-b8bb2754b14adc4b

Source: mp3_sql/data/train_memory.jsonl line 298

Return the first names and last names of employees who earn more than 30000 in salary.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Fname, Lname
FROM employee
WHERE Salary > 30000;
```

Reference:
```sql
SELECT fname ,  lname FROM employee WHERE salary  >  30000
```

## 299. train-303f1a3f10be9a88

Source: mp3_sql/data/train_memory.jsonl line 299

Return the average money requested across all entrepreneurs.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(Money_Requested) AS Average_Money_Requested
FROM entrepreneur;
```

Reference:
```sql
SELECT avg(Money_Requested) FROM entrepreneur
```

## 300. train-eeab029d9c82fcb7

Source: mp3_sql/data/train_memory.jsonl line 300

What is the total checking balance in all accounts?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT SUM(CHECKING.balance) AS total_checking_balance
FROM ACCOUNTS
JOIN SAVINGS ON ACCOUNTS.custid = SAVINGS.custid;
```

Reference:
```sql
SELECT sum(balance) FROM checking
```

## 301. train-83686e71fd80cf6c

Source: mp3_sql/data/train_memory.jsonl line 301

Which attribute definitions have attribute value 0? Give me the attribute name and attribute ID.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT attribute_id, attribute_name
FROM Attribute_Definitions
WHERE attribute_data_type = '0';
```

Reference:
```sql
SELECT t1.attribute_name ,  t1.attribute_id FROM Attribute_Definitions AS t1 JOIN Catalog_Contents_Additional_Attributes AS t2 ON t1.attribute_id  =  t2.attribute_id WHERE t2.attribute_value  =  0
```

## 302. train-94f169a449c3a963

Source: mp3_sql/data/train_memory.jsonl line 302

Find the number of reviews.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS number_of_reviews
FROM review;
```

Reference:
```sql
SELECT count(*) FROM review
```

## 303. train-7eda169781640fee

Source: mp3_sql/data/train_memory.jsonl line 303

List the hardware model name and company name for all the phones that were launched in year 2002 or have RAM size greater than 32.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT phone.Hardware_Model_name, phone.Company_name
FROM phone
WHERE chip_model.Model_name IN (
    SELECT Model_name
    FROM chip_model
    WHERE Launch_year = 2002 OR RAM_MiB > 32
)
```

Reference:
```sql
SELECT T2.Hardware_Model_name ,  T2.Company_name FROM chip_model AS T1 JOIN phone AS T2 ON T1.Model_name  =  T2.chip_model WHERE T1.Launch_year = 2002 OR T1.RAM_MiB  >  32;
```

## 304. train-9ba1fb058e046788

Source: mp3_sql/data/train_memory.jsonl line 304

display the full name (first and last name), and salary of those employees who working in any department located in London.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT employees.FIRST_NAME, employees.LAST_NAME, employees.SALARY
FROM employees
JOIN departments ON employees.DEPARTMENT_ID = departments.DEPARTMENT_ID
JOIN regions ON departments.LOCATION_ID = regions.REGION_ID
WHERE regions.COUNTRY_ID = countries.COUNTRY_ID AND countries.COUNTRY_NAME = 'London';
```

Reference:
```sql
SELECT first_name ,  last_name ,  salary FROM employees AS T1 JOIN departments AS T2 ON T1.department_id  =  T2.department_id JOIN  locations AS T3 ON T2.location_id  =  T3.location_id WHERE  T3.city  =  'London'
```

## 305. train-0eccd882687469d4

Source: mp3_sql/data/train_memory.jsonl line 305

Find the names of users who do not have a first notification of loss record.

Structural comparison: JOIN: 0 -> 1; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT Customers.Customer_name
FROM Customers
WHERE NOT EXISTS (
    SELECT 1
    FROM First_Notification_of_Loss
    WHERE First_Notification_of_Loss.Customer_ID = Customers.Customer_ID
    AND First_Notification_of_Loss.Policy_ID = Customers_Policies.Policy_ID
    AND First_Notification_of_Loss.Service_ID = Services.Service_ID
);
```

Reference:
```sql
SELECT customer_name FROM customers EXCEPT SELECT t1.customer_name FROM customers AS t1 JOIN first_notification_of_loss AS t2 ON t1.customer_id  =  t2.customer_id
```

## 306. train-f8222bd61eed1856

Source: mp3_sql/data/train_memory.jsonl line 306

What is the document type name for the document with name "How to read a book"?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Document_Type_Name FROM Ref_Document_Types WHERE Document_Name = 'How to read a book';
```

Reference:
```sql
SELECT T2.document_type_name FROM All_documents AS T1 JOIN Ref_document_types AS T2 ON T1.document_type_code  =  T2.document_type_code WHERE T1.document_name  =  "How to read a book"
```

## 307. train-ef6eec157a7de09b

Source: mp3_sql/data/train_memory.jsonl line 307

What are the ids of the problems which are reported before 1978-06-26?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Problem_Log.problem_id
FROM Problem_Log
WHERE log_entry_date < '1978-06-26'
```

Reference:
```sql
SELECT problem_id FROM problems WHERE date_problem_reported < "1978-06-26"
```

## 308. train-2e0a6e32440f5261

Source: mp3_sql/data/train_memory.jsonl line 308

Find the phone number of all the customers and staff.

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT Customers.phone_number, Staff.phone_number
FROM Customers
JOIN Staff ON Customers.customer_id = Staff.staff_id;
```

Reference:
```sql
SELECT phone_number FROM customers UNION SELECT phone_number FROM staff
```

## 309. train-95097daebc7787c6

Source: mp3_sql/data/train_memory.jsonl line 309

How many different projects are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT Projects.Code) AS num_projects
FROM Projects;
```

Reference:
```sql
SELECT count(DISTINCT name) FROM projects
```

## 310. train-6fe9797b2a7dc782

Source: mp3_sql/data/train_memory.jsonl line 310

Show the locations that have both performances with more than 2000 attendees and performances with less than 1000 attendees.

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT performance.Location
FROM member_attendance
JOIN performance ON member_attendance.Member_ID = performance.Member_ID
WHERE performance.Attendance BETWEEN 2000 AND 1000;
```

Reference:
```sql
SELECT LOCATION FROM performance WHERE Attendance  >  2000 INTERSECT SELECT LOCATION FROM performance WHERE Attendance  <  1000
```

## 311. train-1ccc914bd169fa6b

Source: mp3_sql/data/train_memory.jsonl line 311

How many people have membership in the club "Pen and Paper Gaming"?

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT COUNT(*) AS total_members
FROM Member_of_club
JOIN Club ON Member_of_club.ClubID = Club.ClubID
WHERE ClubName = 'Pen and Paper Gaming';
```

Reference:
```sql
SELECT count(*) FROM club AS t1 JOIN member_of_club AS t2 ON t1.clubid  =  t2.clubid JOIN student AS t3 ON t2.stuid  =  t3.stuid WHERE t1.clubname  =  "Pen and Paper Gaming"
```

## 312. train-704f5830a81562ed

Source: mp3_sql/data/train_memory.jsonl line 312

List the camera lens names containing substring "Digital".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT name
FROM camera_lens
WHERE name LIKE '%Digital%';
```

Reference:
```sql
SELECT name FROM camera_lens WHERE name LIKE "%Digital%"
```

## 313. train-1e59db56f53daff2

Source: mp3_sql/data/train_memory.jsonl line 313

what are the first name and last name of all candidates?

Structural comparison: JOIN: 3 -> 1

Draft:
```sql
SELECT People.first_name, People.last_name
FROM People
JOIN Candidates ON People.person_id = Candidates.candidate_id
JOIN Students ON Students.person_id = People.person_id
JOIN Candidates_Assessment ON Candidates.candidate_id = Candidates_Assessment(candidate_id)
WHERE Candidates_Assessment.assessment_date IS NULL;
```

Reference:
```sql
SELECT T2.first_name ,  T2.last_name FROM candidates AS T1 JOIN people AS T2 ON T1.candidate_id = T2.person_id
```

## 314. train-43ea2a191fff1e8c

Source: mp3_sql/data/train_memory.jsonl line 314

Show the type of school and the number of buses for each type.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT school.Type, COUNT(school_bus.School_ID) AS number_of_buses
FROM school
JOIN school_bus ON school.School_ID = school_bus.School_ID
GROUP BY school.Type;
```

Reference:
```sql
SELECT T2.type ,  count(*) FROM school_bus AS T1 JOIN school AS T2 ON T1.school_id  =  T2.school_id GROUP BY T2.type
```

## 315. train-36b90ba506a753e2

Source: mp3_sql/data/train_memory.jsonl line 315

How many acting statuses are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT management.Temporary_acting) AS Acting_statuses
FROM management;
```

Reference:
```sql
SELECT count(DISTINCT temporary_acting) FROM management
```

## 316. train-e8430381eda90a6e

Source: mp3_sql/data/train_memory.jsonl line 316

Show name, class, and date for all races.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Race.Name, Race.Class, Race.Date
FROM race
```

Reference:
```sql
SELECT name ,  CLASS ,  date FROM race
```

## 317. train-2979e2d2c9d11169

Source: mp3_sql/data/train_memory.jsonl line 317

What are the team and starting year of technicians?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT technician.Team, technician.Starting_Year
FROM technician
```

Reference:
```sql
SELECT Team ,  Starting_Year FROM technician
```

## 318. train-2f4aae5c00c66e40

Source: mp3_sql/data/train_memory.jsonl line 318

For any rating where the name of reviewer is the same as the director of the movie, return the reviewer name, movie title, and number of stars.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT r.name, m.title, r.stars
FROM Reviewer r
JOIN Rating rR ON r.rID = rR.rID
JOIN Movie m ON r.mID = m.mID
WHERE r.name = m.director;
```

Reference:
```sql
SELECT DISTINCT T3.name ,  T2.title ,  T1.stars FROM Rating AS T1 JOIN Movie AS T2 ON T1.mID  =  T2.mID JOIN Reviewer AS T3 ON T1.rID  =  T3.rID WHERE T2.director  =  T3.name
```

## 319. train-3a4034dbf625377f

Source: mp3_sql/data/train_memory.jsonl line 319

What are the names of actors who are not 20 years old?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Name
FROM actor
WHERE age != 20;
```

Reference:
```sql
SELECT Name FROM actor WHERE Age != 20
```

## 320. train-c792569ea9025b61

Source: mp3_sql/data/train_memory.jsonl line 320

What are the names and types of the companies that have ever operated a flight?

Structural comparison: Negation: 1 -> 0

Draft:
```sql
SELECT f.Company_id, f.Company_name, o.Type
FROM flight f
JOIN operate_company o ON f.airport_id = o.id
WHERE o.Company_id IS NOT NULL;
```

Reference:
```sql
SELECT T1.name ,  T1.type FROM operate_company AS T1 JOIN flight AS t2 ON T1.id  =  T2.company_id
```

## 321. train-5711a68e00a58dab

Source: mp3_sql/data/train_memory.jsonl line 321

List the nations that have more than two ships.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT ship.Nationality
FROM mission
JOIN ship ON mission.Ship_ID = ship.Ship_ID
WHERE mission.Fate = 'Fate' AND mission.Launched_Year = 2020;
```

Reference:
```sql
SELECT Nationality FROM ship GROUP BY Nationality HAVING COUNT(*)  >  2
```

## 322. train-3f6a11fd7358ef39

Source: mp3_sql/data/train_memory.jsonl line 322

How many products are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM Products;
```

Reference:
```sql
SELECT count(*) FROM Products
```

## 323. train-82fde3c487c1785b

Source: mp3_sql/data/train_memory.jsonl line 323

List the id and type of each thing, and the details of the organization that owns it.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Things thing_id, Things.service_type_code, Organizations.organization_id
FROM Things
JOIN Organizations ON Things.organization_id = Organizations.organization_id;
```

Reference:
```sql
SELECT T1.thing_id ,  T1.type_of_Thing_Code ,  T2.organization_details FROM Things AS T1 JOIN Organizations AS T2 ON T1.organization_id  =  T2.organization_id
```

## 324. train-df9e976ed6481735

Source: mp3_sql/data/train_memory.jsonl line 324

Which studios have an average gross of over 4500000?

Structural comparison: JOIN: 1 -> 0; Aggregates: ['AVG', 'AVG'] -> ['avg']

Draft:
```sql
SELECT film.Studio, AVG(film_market_estimation.Gross_in_dollar) AS average_gross
FROM film
JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
GROUP BY film.Studio
HAVING AVG(film_market_estimation.Gross_in_dollar) > 4500000;
```

Reference:
```sql
SELECT Studio FROM film GROUP BY Studio HAVING avg(Gross_in_dollar)  >=  4500000
```

## 325. train-3da28649a3fa22e9

Source: mp3_sql/data/train_memory.jsonl line 325

Find the average price of wines that are not produced from Sonoma county.

Structural comparison: JOIN: 0 -> 1; Negation: 0 -> 1

Draft:
```sql
SELECT AVG(wine.Price) AS AveragePrice
FROM wine
WHERE wine.State = 'Sonoma' AND wine.Appelation = 'Sonoma';
```

Reference:
```sql
SELECT avg(price) FROM wine WHERE Appelation NOT IN (SELECT T1.Appelation FROM APPELLATIONS AS T1 JOIN WINE AS T2 ON T1.Appelation  =  T2.Appelation WHERE T1.County  =  'Sonoma')
```

## 326. train-f220bbfc64a0205f

Source: mp3_sql/data/train_memory.jsonl line 326

What are the names of the enzymes used in the medicine  Amisulpride that acts as inhibitors?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT enzyme.name
FROM enzyme
JOIN medicine_enzyme_interaction ON enzyme.id = medicine_enzyme_interaction.enzyme_id
JOIN medicine ON medicine_enzyme_interaction.medicine_id = medicine.id
WHERE medicine.name = 'Amisulpride' AND interaction_type = 'inhibitor';
```

Reference:
```sql
SELECT T1.name FROM enzyme AS T1 JOIN medicine_enzyme_interaction AS T2 ON T1.id  =  T2.enzyme_id JOIN medicine AS T3 ON T2.medicine_id  =  T3.id WHERE T3.name  =  'Amisulpride' AND T2.interaction_type  =  'inhibitor'
```

## 327. train-4e41d7ad9e89a2ee

Source: mp3_sql/data/train_memory.jsonl line 327

Return the total and minimum enrollments across all schools.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT SUM(university.Enrollment) AS total_enrollments, MIN(university.Enrollment) AS minimum_enrollments
FROM university;
```

Reference:
```sql
SELECT sum(enrollment) ,  min(enrollment) FROM university
```

## 328. train-df49a090e1191727

Source: mp3_sql/data/train_memory.jsonl line 328

What are the players who played for Columbus Crew, and how many years did each play for?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT p.Player, p.Years_Played, p.Total_WL, p.Doubles_WL
FROM player p
WHERE p.Team = (SELECT Team_id FROM team WHERE Name = 'Columbus Crew');
```

Reference:
```sql
SELECT T1.Player , T1.Years_Played FROM player AS T1 JOIN team AS T2 ON T1.Team  =  T2.Team_id WHERE T2.Name  =  "Columbus Crew"
```

## 329. train-9b2dbbe062cd32b9

Source: mp3_sql/data/train_memory.jsonl line 329

Show the nations that have both hosts older than 45 and hosts younger than 35.

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT host.Nationality
FROM host
JOIN party_host ON host.Host_ID = party_host.Host_ID
WHERE party_host.Is_Main_in_Charge = true
AND host.Age < '45'
AND host.Age > '35';
```

Reference:
```sql
SELECT Nationality FROM HOST WHERE Age  >  45 INTERSECT SELECT Nationality FROM HOST WHERE Age  <  35
```

## 330. train-f7fe11541174f450

Source: mp3_sql/data/train_memory.jsonl line 330

Who has written a paper that has the word "Functional" in its title? Return the first names of the authors.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Authors.fname
FROM Authors
JOIN Authorship ON Authors.authID = Authorship.authID
JOIN Papers ON Authorship.paperID = Papers.paperID
WHERE Papers.title LIKE '%Functional%';
```

Reference:
```sql
SELECT t1.fname FROM authors AS t1 JOIN authorship AS t2 ON t1.authid  =  t2.authid JOIN papers AS t3 ON t2.paperid  =  t3.paperid WHERE t3.title LIKE "%Functional%"
```

## 331. train-6ffd9e8286bb9057

Source: mp3_sql/data/train_memory.jsonl line 331

Please show the industries of companies in descending order of the number of companies.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Industry
FROM Companies
ORDER BY Industry DESC;
```

Reference:
```sql
SELECT Industry FROM Companies GROUP BY Industry ORDER BY COUNT(*) DESC
```

## 332. train-08b4531c9bcb72e2

Source: mp3_sql/data/train_memory.jsonl line 332

What is the total number of hours per work and number of games played by David Shieber?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT SUM(SportsInfo.HoursPerWeek) AS total_hours_per_work, SUM(SportsInfo.GamesPlayed) AS total_games_played
FROM Student
JOIN SportsInfo ON Student.StuID = SportsInfo.StuID
WHERE Student.LName = 'David' AND Student.Fname = 'Shieber';
```

Reference:
```sql
SELECT sum(hoursperweek) ,  sum(gamesplayed) FROM Sportsinfo AS T1 JOIN Student AS T2 ON T1.StuID  =  T2.StuID WHERE T2.Fname  =  "David" AND T2.Lname  =  "Shieber"
```

## 333. train-c20ce7c60550aad1

Source: mp3_sql/data/train_memory.jsonl line 333

Show the names of authors from college "Florida" or "Temple"

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT submission.Author, submission.College
FROM submission
JOIN Acceptance ON submission.Submission_ID = acceptance.Submission_ID
JOIN workshop ON acceptance.Workshop_ID = workshop.Workshop_ID
WHERE submission.College IN ('Florida', 'Temple');
```

Reference:
```sql
SELECT Author FROM submission WHERE College  =  "Florida" OR College  =  "Temple"
```

## 334. train-badc67c0e3bb975d

Source: mp3_sql/data/train_memory.jsonl line 334

Show all ages and corresponding number of students.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Age, COUNT(*) AS Number_of_students
FROM Student
GROUP BY Age;
```

Reference:
```sql
SELECT age ,  count(*) FROM Student GROUP BY age
```

## 335. train-1305bbdd1ed7ab04

Source: mp3_sql/data/train_memory.jsonl line 335

List the publisher of the publication with the highest price.

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT publication.Publisher
FROM publication
WHERE publication.Price = (SELECT MAX(Price) FROM publication);
```

Reference:
```sql
SELECT Publisher FROM publication ORDER BY Price DESC LIMIT 1
```

## 336. train-49ec2abae154e519

Source: mp3_sql/data/train_memory.jsonl line 336

Show the names and main services for train stations that have the top three total number of passengers.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 1 -> 0

Draft:
```sql
SELECT station.Name, station.Main_Services
FROM station
JOIN train_station ON station.Station_ID = train_station.Station_ID
WHERE train_station.Train_ID IN (
    SELECT Train_ID
    FROM train
    GROUP BY Train_ID
    ORDER BY Total_Passengers DESC
    LIMIT 3
);
```

Reference:
```sql
SELECT name ,  main_services FROM station ORDER BY total_passengers DESC LIMIT 3
```

## 337. train-34bda2d06aa362d0

Source: mp3_sql/data/train_memory.jsonl line 337

which gender got the highest average uncertain ratio.

Structural comparison: LIMIT: 0 -> 1; Aggregates: ['AVG', 'AVG'] -> ['avg']

Draft:
```sql
SELECT People_ID, Gender, AVG(Candidate.Oppose_rate) AS Oppose_avg, AVG(Candidate.Unsure_rate) AS Unsure_avg
FROM candidate
JOIN people ON candidate.People_ID = people.People_ID
GROUP BY People_ID, Gender
ORDER BY Unsure_avg DESC;
```

Reference:
```sql
SELECT t1.sex FROM people AS t1 JOIN candidate AS t2 ON t1.people_id  =  t2.people_id GROUP BY t1.sex ORDER BY avg(t2.unsure_rate) DESC LIMIT 1
```

## 338. train-e8c393ded3f1f6b7

Source: mp3_sql/data/train_memory.jsonl line 338

Show the start dates and end dates of all the apartment bookings made by guests with gender code "Female".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Apartment_Bookings.booking_start_date, Apartment_Bookings.booking_end_date
FROM Apartment_Bookings
JOIN Guests ON Apartment_Bookings.guest_id = Guests.guest_id
WHERE Guests.gender_code = 'Female';
```

Reference:
```sql
SELECT T1.booking_start_date ,  T1.booking_start_date FROM Apartment_Bookings AS T1 JOIN Guests AS T2 ON T1.guest_id  =  T2.guest_id WHERE T2.gender_code  =  "Female"
```

## 339. train-9d9c5c07fc78a763

Source: mp3_sql/data/train_memory.jsonl line 339

What are the ids of all aircrafts that can cover a distance of more than 1000?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT aircraft.aid
FROM aircraft
WHERE aircraft.distance > 1000;
```

Reference:
```sql
SELECT aid FROM Aircraft WHERE distance  >  1000
```

## 340. train-a3cfb56e66cc8d5b

Source: mp3_sql/data/train_memory.jsonl line 340

Which country is the airport that has the highest altitude located in?

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT airports.country, airports.altitude
FROM airports
WHERE airports.altitude IS MAX(airports.altitude);
```

Reference:
```sql
SELECT country FROM airports ORDER BY elevation DESC LIMIT 1
```

## 341. train-1cf9e9ef249e6172

Source: mp3_sql/data/train_memory.jsonl line 341

What are the lifespans of representatives in descending order of vote percent?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT representative.Lifespan
FROM election
JOIN representative ON election.Representative_ID = representative.Representative_ID
ORDER BY Vote_Percent DESC;
```

Reference:
```sql
SELECT T2.Lifespan FROM election AS T1 JOIN representative AS T2 ON T1.Representative_ID  =  T2.Representative_ID ORDER BY Vote_Percent DESC
```

## 342. train-46a7653b084fb5e0

Source: mp3_sql/data/train_memory.jsonl line 342

Show the names of phones that are on market with number of shops greater than 50.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT phone.Name
FROM phone
JOIN market ON phone.Phone_ID = phone_market.Phone_ID
WHERE market.Market_ID = market.Market_ID
AND market.Num_of_shops > 50;
```

Reference:
```sql
SELECT T3.Name FROM phone_market AS T1 JOIN market AS T2 ON T1.Market_ID  =  T2.Market_ID JOIN phone AS T3 ON T1.Phone_ID  =  T3.Phone_ID WHERE T2.Num_of_shops  >  50
```

## 343. train-77fbe49d92ca5a8f

Source: mp3_sql/data/train_memory.jsonl line 343

What are the ids of instructors who didnt' teach?

Structural comparison: JOIN: 12 -> 0; Set operations: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT instructor.ID
FROM instructor
WHERE instructor.ID NOT IN (
    SELECT ID
    FROM teaches
    JOIN section ON teaches.course_id = section.course_id
    JOIN course ON section.course_id = course.course_id
    JOIN takes ON section.course_id = takes.course_id
    JOIN course ON course.course_id = takes.course_id
    JOIN section ON section.course_id = teaches.course_id
    JOIN takes ON takes.course_id = section.course_id
    JOIN section ON section.course_id = teaches.course_id
    JOIN course ON course.course_id = section.course_id
    JOIN instructor ON instructor.ID = teaches.ID
    JOIN department ON instructor.dept_name = department.dept_name
    JOIN takes ON takes.dept_name = instructor.dept_name
    JOIN teaches ON teaches.dept_name = instructor.dept_name
);
```

Reference:
```sql
SELECT id FROM instructor EXCEPT SELECT id FROM teaches
```

## 344. train-350da26d095fa6c2

Source: mp3_sql/data/train_memory.jsonl line 344

List all statement ids and statement details.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Statement_ID, Statement_Details
FROM Statements;
```

Reference:
```sql
SELECT STATEMENT_ID ,  statement_details FROM Statements
```

## 345. train-d3cac4b8a409cc58

Source: mp3_sql/data/train_memory.jsonl line 345

What are the titles of films that are either longer than 100 minutes or rated PG other than those that cost more than 200 to replace?

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT film.title
FROM film
WHERE film.length > 100 OR film.rating = 'PG'
AND film.replacement_cost < 200;
```

Reference:
```sql
SELECT title FROM film WHERE LENGTH  >  100 OR rating  =  'PG' EXCEPT SELECT title FROM film WHERE replacement_cost  >  200
```

## 346. train-6879e98b6cd54ea6

Source: mp3_sql/data/train_memory.jsonl line 346

Find the name of physicians whose position title contains the word 'senior'.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Physician.Name
FROM Physician
WHERE Physician.Position LIKE '%senior%';
```

Reference:
```sql
SELECT name FROM physician WHERE POSITION LIKE '%senior%'
```

## 347. train-b8b7d9380d12063a

Source: mp3_sql/data/train_memory.jsonl line 347

Show the average price of hotels for each star rating code.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(price_range) AS average_price
FROM Hotels
GROUP BY star_rating_code;
```

Reference:
```sql
SELECT star_rating_code ,  avg(price_range) FROM HOTELS GROUP BY star_rating_code
```

## 348. train-fd1408498162dab8

Source: mp3_sql/data/train_memory.jsonl line 348

Find the name and hours of the students whose tryout decision is yes.

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT pName, pID
FROM Player
WHERE decision = 'yes';
```

Reference:
```sql
SELECT T1.pName ,  T1.HS FROM player AS T1 JOIN tryout AS T2 ON T1.pID  =  T2.pID WHERE T2.decision  =  'yes'
```

## 349. train-de08594b4d031902

Source: mp3_sql/data/train_memory.jsonl line 349

How many different classes are there?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS NUM_CLASSES
FROM CLASS;
```

Reference:
```sql
SELECT count(DISTINCT class_code) FROM CLASS
```

## 350. train-bec6c5a336d7f984

Source: mp3_sql/data/train_memory.jsonl line 350

List the name of all rooms sorted by their prices.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Rooms.roomName, Rooms.basePrice
FROM Reservations
JOIN Rooms ON Reservations.Room = Rooms.RoomId
ORDER BY Rooms.basePrice ASC
```

Reference:
```sql
SELECT roomName FROM Rooms ORDER BY basePrice;
```

## 351. train-e37d507ff31c6fb8

Source: mp3_sql/data/train_memory.jsonl line 351

How many staff does each project has? List the project id and the number in an ascending order.

Structural comparison: Aggregates: ['COUNT'] -> ['count', 'count']

Draft:
```sql
SELECT Projects.project_id, COUNT(Projects.project_id) AS number_of_staff
FROM Projects
JOIN Project_Staff ON Projects.project_id = Project_Staff.project_id
GROUP BY Projects.project_id
ORDER BY number_of_staff ASC;
```

Reference:
```sql
SELECT T1.project_id ,  count(*) FROM Project_Staff AS T1 JOIN Projects AS T2 ON T1.project_id  =  T2.project_id GROUP BY T1.project_id ORDER BY count(*) ASC
```

## 352. train-7f39bf15d85e52fa

Source: mp3_sql/data/train_memory.jsonl line 352

Show the names of members and names of colleges they go to.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT member.Name, college.Name
FROM member
JOIN college ON member.College_ID = college.College_ID;
```

Reference:
```sql
SELECT T2.Name ,  T1.Name FROM college AS T1 JOIN member AS T2 ON T1.College_ID  =  T2.College_ID
```

## 353. train-d3fd06eeaaf6eb90

Source: mp3_sql/data/train_memory.jsonl line 353

What are the first names of all students that are not enrolled in courses?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Student.Fname
FROM Student
WHERE Student.StuID NOT IN (
    SELECT StuID
    FROM Enrolled_in
    WHERE Enrolled_in.CID = Course.CID
    AND Enrolled_in.Grade = 'F'
);
```

Reference:
```sql
SELECT Fname FROM STUDENT WHERE StuID NOT IN (SELECT StuID FROM ENROLLED_IN)
```

## 354. train-de9cff78fbf37ca4

Source: mp3_sql/data/train_memory.jsonl line 354

Show the crime rates of counties in ascending order of number of police officers.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT crime_rate
FROM county_public_safety
ORDER BY Police_officers ASC;
```

Reference:
```sql
SELECT Crime_rate FROM county_public_safety ORDER BY Police_officers ASC
```

## 355. train-f5872dc5b2d9d77b

Source: mp3_sql/data/train_memory.jsonl line 355

How many students does LORIA ONDERSMA teaches?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS total_students
FROM list
JOIN teachers ON list.Classroom = teachers.Classroom
WHERE list.LastName = 'LORIA ONDERSMA';
```

Reference:
```sql
SELECT count(*) FROM list AS T1 JOIN teachers AS T2 ON T1.classroom  =  T2.classroom WHERE T2.firstname  =  "LORIA" AND T2.lastname  =  "ONDERSMA"
```

## 356. train-055f591105f048a6

Source: mp3_sql/data/train_memory.jsonl line 356

What are the different membership levels?

Structural comparison: DISTINCT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Level
FROM member
```

Reference:
```sql
SELECT count(DISTINCT LEVEL) FROM member
```

## 357. train-af36ac8cc6308411

Source: mp3_sql/data/train_memory.jsonl line 357

Show all artist names and the number of exhibitions for each artist.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT artist.Name, COUNT(exhibition_record.Attendance) AS num_exhibitions
FROM artist
JOIN exhibition ON artist.Artist_ID = exhibition.Artist_ID
JOIN exhibition_record ON exhibition.Exhibition_ID = exhibition_record.Exhibition_ID
GROUP BY artist.Artist_ID, artist.Name;
```

Reference:
```sql
SELECT T2.name ,  count(*) FROM exhibition AS T1 JOIN artist AS T2 ON T1.artist_id  =  T2.artist_id GROUP BY T1.artist_id
```

## 358. train-f5d14b06f769bf9e

Source: mp3_sql/data/train_memory.jsonl line 358

Find the unit of measurement and product category code of product named "chervil".

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Products.product_category_code, Products.product_description
FROM Products
WHERE product_name = 'chervil';
```

Reference:
```sql
SELECT t2.unit_of_measure ,  t2.product_category_code FROM products AS t1 JOIN ref_product_categories AS t2 ON t1.product_category_code  =  t2.product_category_code WHERE t1.product_name  =  "chervil"
```

## 359. train-486036d2071dc32b

Source: mp3_sql/data/train_memory.jsonl line 359

Show the name of buildings that do not have any institution.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT building.Name
FROM building
WHERE building.building_id NOT IN (
    SELECT building_id
    FROM institution
    WHERE institution.Institution_id IS NULL
);
```

Reference:
```sql
SELECT name FROM building WHERE building_id NOT IN (SELECT building_id FROM institution)
```

## 360. train-559decd70600219c

Source: mp3_sql/data/train_memory.jsonl line 360

What are the names of perpetrators?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Name FROM people WHERE Killed = 1;
```

Reference:
```sql
SELECT T1.Name FROM people AS T1 JOIN perpetrator AS T2 ON T1.People_ID  =  T2.People_ID
```

## 361. train-e72a0469a829f0e6

Source: mp3_sql/data/train_memory.jsonl line 361

What are the names of all campuses located at Chico?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Campus FROM Campuses WHERE Location = 'Chico';
```

Reference:
```sql
SELECT campus FROM campuses WHERE LOCATION  =  "Chico"
```

## 362. train-cdb283e43e405ca7

Source: mp3_sql/data/train_memory.jsonl line 362

How many different kinds of clients are supported by the web clients accelerators?

Structural comparison: JOIN: 2 -> 0; GROUP BY: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT Web_client_accelerator.Client)
FROM Web_client_accelerator
JOIN accelerator_compatible_browser ON Web_client_accelerator.id = accelerator_compatible_browser.accelerator_id
JOIN browser ON accelerator_compatible_browser.browser_id = browser.id
GROUP BY Web_client_accelerator.Client;
```

Reference:
```sql
SELECT count(DISTINCT client) FROM web_client_accelerator
```

## 363. train-999d1ef3fbfb7dae

Source: mp3_sql/data/train_memory.jsonl line 363

Show the countries that have both managers of age above 50 and managers of age below 46.

Structural comparison: JOIN: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT manager.Country
FROM manager
JOIN railway_manage ON manager.Manager_ID = railway_manage.Manager_ID
WHERE manager.Age > 50 OR manager.Age < 46;
```

Reference:
```sql
SELECT Country FROM manager WHERE Age  >  50 INTERSECT SELECT Country FROM manager WHERE Age  <  46
```

## 364. train-058f5da2e8886f16

Source: mp3_sql/data/train_memory.jsonl line 364

Show the average amount of transactions for different lots.

Structural comparison: JOIN: 4 -> 1; GROUP BY: 0 -> 1

Draft:
```sql
SELECT AVG(purchase_details) AS average_amount
FROM Transactions_Lots
JOIN Purchases ON Transactions_Lots.transaction_id = Purchases.purchase_transaction_id
JOIN Transactions ON Transactions_Lots.transaction_id = Transactions.transaction_id
JOIN Investors ON Transactions.investor_id = Investors.investor_id
JOIN Ref_Transaction_Types ON Transactions.transaction_type_code = Ref_Transaction_Types.transaction_type_code;
```

Reference:
```sql
SELECT T2.lot_id ,  avg(amount_of_transaction) FROM TRANSACTIONS AS T1 JOIN Transactions_Lots AS T2 ON T1.transaction_id  =  T2.transaction_id GROUP BY T2.lot_id
```

## 365. train-75500d9015b99797

Source: mp3_sql/data/train_memory.jsonl line 365

Show the names of all the donors except those whose donation amount less than 9.

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT donator_name
FROM endowment
WHERE amount >= 9;
```

Reference:
```sql
SELECT donator_name FROM endowment EXCEPT SELECT donator_name FROM endowment WHERE amount  <  9
```

## 366. train-fc8720c95292b1d0

Source: mp3_sql/data/train_memory.jsonl line 366

Return the names of all regions other than Denmark.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT region.Region_name
FROM region
WHERE Region_name != 'Denmark';
```

Reference:
```sql
SELECT region_name FROM region WHERE region_name != 'Denmark'
```

## 367. train-a3e48317847c119f

Source: mp3_sql/data/train_memory.jsonl line 367

What are the categories of music festivals for which there have been more than 1 music festival?

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Negation: 2 -> 0; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Category
FROM music_festival
WHERE Volume_Issue IS NOT NULL AND Volume_Issue != ''
```

Reference:
```sql
SELECT Category FROM music_festival GROUP BY Category HAVING COUNT(*)  >  1
```

## 368. train-41add909245fd363

Source: mp3_sql/data/train_memory.jsonl line 368

Show the name of the customer who has the most orders.

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
WHERE Customers.customer_id IN (
    SELECT Customer_Orders.customer_id
    FROM Customer_Orders
    JOIN Customer_Address_History ON Customer_Orders.customer_id = Customer_Address_History.address_id
    JOIN Addresses ON Customer_Address_History.address_id = Addresses.address_id
    GROUP BY Customer_Orders.customer_id
    ORDER BY COUNT(Customer_Orders.customer_id) DESC
    LIMIT 1
);
```

Reference:
```sql
SELECT T1.customer_name FROM customers AS T1 JOIN customer_orders AS T2 ON T1.customer_id  =  T2.customer_id GROUP BY T1.customer_id ORDER BY count(*) DESC LIMIT 1
```

## 369. train-7f947d182cd1666f

Source: mp3_sql/data/train_memory.jsonl line 369

What is the average unit price of tracks that belong to Jazz genre?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT AVG(UnitPrice) AS AverageUnitPrice
FROM Track
WHERE GenreId = (SELECT GenreId FROM Genre WHERE Name = 'Jazz');
```

Reference:
```sql
SELECT AVG(UnitPrice) FROM GENRE AS T1 JOIN TRACK AS T2 ON T1.GenreId  =  T2.GenreId WHERE T1.Name  =  "Jazz"
```

## 370. train-37edfd8b76381f09

Source: mp3_sql/data/train_memory.jsonl line 370

What are the instruments are used in the song "Le Pop"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Instruments.Instrument
FROM Songs
JOIN Instruments ON Songs.SongId = Instruments.SongId
WHERE Title = 'Le Pop';
```

Reference:
```sql
SELECT instrument FROM instruments AS T1 JOIN songs AS T2 ON T1.songid  =  T2.songid WHERE title  =  "Le Pop"
```

## 371. train-b9a9b00b4f24fab8

Source: mp3_sql/data/train_memory.jsonl line 371

What are the venues of all the matches? Sort them in the descending order of match date.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Venue
FROM match
ORDER BY Date DESC;
```

Reference:
```sql
SELECT venue FROM MATCH ORDER BY date DESC
```

## 372. train-ca364df9233f8fbd

Source: mp3_sql/data/train_memory.jsonl line 372

What are the names of all friends who are from New York?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT name
FROM PersonFriend
WHERE city = 'New York';
```

Reference:
```sql
SELECT T2.name FROM Person AS T1 JOIN PersonFriend AS T2 ON T1.name  =  T2.friend WHERE T1.city  =  'new york city'
```

## 373. train-5caa43c0f8604c6d

Source: mp3_sql/data/train_memory.jsonl line 373

Show the names of pilots from team "Bradley" or "Fordham".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT p.Pilot_name
FROM pilot p
WHERE p.Team = 'Bradley' OR p.Team = 'Fordham';
```

Reference:
```sql
SELECT Pilot_name FROM pilot WHERE Team  =  "Bradley" OR Team  =  "Fordham"
```

## 374. train-a4b6ea385ae1887d

Source: mp3_sql/data/train_memory.jsonl line 374

Which product has been ordered most number of times?

Structural comparison: JOIN: 2 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Products.product_details
FROM Customer_Orders
JOIN Order_Items ON Customer_Orders.order_id = Order_Items.order_id
JOIN Products ON Order_Items.product_id = Products.product_id
GROUP BY Product_Details
ORDER BY order_quantity DESC
LIMIT 1;
```

Reference:
```sql
SELECT t2.product_details FROM order_items AS t1 JOIN products AS t2 ON t1.product_id  =  t2.product_id GROUP BY t1.product_id ORDER BY count(*) DESC LIMIT 1
```

## 375. train-3ffb660c63dc6910

Source: mp3_sql/data/train_memory.jsonl line 375

Show the names of players and names of their coaches.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT p.Player_name, c.Club_name
FROM player p
JOIN coach c ON p.Player_ID = c.Coach_ID;
```

Reference:
```sql
SELECT T3.Player_name ,  T2.coach_name FROM player_coach AS T1 JOIN coach AS T2 ON T1.Coach_ID  =  T2.Coach_ID JOIN player AS T3 ON T1.Player_ID  =  T3.Player_ID
```

## 376. train-0dd4556e442a0a44

Source: mp3_sql/data/train_memory.jsonl line 376

Return the name of the youngest captain.

Structural comparison: JOIN: 1 -> 0; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MIN'] -> []

Draft:
```sql
SELECT captain.Name
FROM captain
JOIN Ship ON captain.Ship_ID = Ship.Ship_ID
WHERE captain.age IS NULL OR captain.age < (SELECT MIN(age) FROM captain);
```

Reference:
```sql
SELECT name FROM captain ORDER BY age LIMIT 1
```

## 377. train-19886ebe749ac61d

Source: mp3_sql/data/train_memory.jsonl line 377

What are the names of all the circuits that are in the UK or Malaysia?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT circuits.name
FROM circuits
WHERE circuits.country IN ('UK', 'Malaysia');
```

Reference:
```sql
SELECT name FROM circuits WHERE country = "UK" OR country = "Malaysia"
```

## 378. train-4437a08250758431

Source: mp3_sql/data/train_memory.jsonl line 378

What is the name of the body builder with the greatest body weight?

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT People.Name
FROM body_builder
JOIN people ON body_builder.People_ID = people.People_ID
WHERE body_builder.Total > (SELECT MAX(Total) FROM body_builder);
```

Reference:
```sql
SELECT T2.Name FROM body_builder AS T1 JOIN people AS T2 ON T1.People_ID  =  T2.People_ID ORDER BY T2.Weight DESC LIMIT 1
```

## 379. train-f45d1fc2791a022d

Source: mp3_sql/data/train_memory.jsonl line 379

Show the names of journalists from "England" or "Wales".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT journalist.Name
FROM journalist
WHERE Nationality IN ('England', 'Wales');
```

Reference:
```sql
SELECT Name FROM journalist WHERE Nationality  =  "England" OR Nationality  =  "Wales"
```

## 380. train-abae4215b9bfb215

Source: mp3_sql/data/train_memory.jsonl line 380

Find names of the document without any images.

Structural comparison: JOIN: 0 -> 2; Set operations: 0 -> 1

Draft:
```sql
SELECT document_name
FROM Documents
WHERE image_id IS NULL;
```

Reference:
```sql
SELECT document_name FROM documents EXCEPT SELECT t1.document_name FROM documents AS t1 JOIN document_sections AS t2 ON t1.document_code  =  t2.document_code JOIN document_sections_images AS t3 ON t2.section_id  =  t3.section_id
```

## 381. train-e1b99c4baa3b4765

Source: mp3_sql/data/train_memory.jsonl line 381

Which customers have orders with status "Packing"? Give me the customer names.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Customers.customer_name
FROM Customers
JOIN Orders ON Customers.customer_id = Orders.customer_id
WHERE Orders.order_status = 'Packing';
```

Reference:
```sql
SELECT DISTINCT T1.customer_name FROM customers AS T1 JOIN orders AS T2 ON T1.customer_id = T2.customer_id WHERE T2.order_status = "Packing"
```

## 382. train-c78a44fe2b515403

Source: mp3_sql/data/train_memory.jsonl line 382

What are the locations of all the gas stations ordered by opening year?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Location
FROM gas_station
ORDER BY Open_Year;
```

Reference:
```sql
SELECT LOCATION FROM gas_station ORDER BY open_year
```

## 383. train-60bd2285198668cf

Source: mp3_sql/data/train_memory.jsonl line 383

Find the id of the product ordered the most often on invoices.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT Bookings_Order_ID FROM Customer_Orders ORDER BY Order_Quantity DESC LIMIT 1;
```

Reference:
```sql
SELECT Product_ID FROM INVOICES GROUP BY Product_ID ORDER BY COUNT(*) DESC LIMIT 1
```

## 384. train-6336bdedebe587a0

Source: mp3_sql/data/train_memory.jsonl line 384

Show the party that has the most people.

Structural comparison: Aggregates: [] -> ['COUNT']

Draft:
```sql
SELECT people.Party
FROM people
WHERE people.Party = (
    SELECT people.Party
    FROM people
    GROUP BY people.Party
    ORDER BY people.Party DESC
    LIMIT 1
);
```

Reference:
```sql
SELECT Party FROM people GROUP BY Party ORDER BY COUNT(*) DESC LIMIT 1
```

## 385. train-0d7f08e42a2cbead

Source: mp3_sql/data/train_memory.jsonl line 385

What are the names of the climbers, ordered by points descending?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Name 
FROM climber
ORDER BY Points DESC;
```

Reference:
```sql
SELECT Name FROM climber ORDER BY Points DESC
```

## 386. train-b18d83619b2b2bef

Source: mp3_sql/data/train_memory.jsonl line 386

Order denominations in descending order of the count of schools with the denomination. Return each denomination with the count of schools.

Structural comparison: Aggregates: ['COUNT'] -> ['COUNT', 'COUNT']

Draft:
```sql
SELECT Colors, COUNT(*) AS Count
FROM school_details
GROUP BY Colors
ORDER BY Count DESC;
```

Reference:
```sql
SELECT Denomination ,  COUNT(*) FROM school GROUP BY Denomination ORDER BY COUNT(*) DESC
```

## 387. train-36cf9096be3f2ecb

Source: mp3_sql/data/train_memory.jsonl line 387

What are the hometowns that are shared by at least two gymnasts?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT people.Hometown
FROM people
WHERE People_ID IN (
    SELECT People_ID
    FROM gymnast
    GROUP BY Gymnast_ID
    HAVING COUNT(*) > 1
)
```

Reference:
```sql
SELECT T2.Hometown FROM gymnast AS T1 JOIN people AS T2 ON T1.Gymnast_ID  =  T2.People_ID GROUP BY T2.Hometown HAVING COUNT(*)  >=  2
```

## 388. train-135f96f133e70b78

Source: mp3_sql/data/train_memory.jsonl line 388

Find the average number of factories for the manufacturers that have more than 20 shops.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(Num_of_Shops) AS Average_Factories
FROM manufacturer
WHERE Num_of_Shops > 20;
```

Reference:
```sql
SELECT avg(Num_of_Factories) FROM manufacturer WHERE num_of_shops  >  20
```

## 389. train-061127fb8bf5c43f

Source: mp3_sql/data/train_memory.jsonl line 389

Which part fault requires the most number of skills to fix? List part id and name.

Structural comparison: JOIN: 3 -> 2

Draft:
```sql
SELECT Parts.part_id, Parts.part_name
FROM Parts
JOIN Part_Faults ON Parts.part_id = Part_Faults.part_id
JOIN Skills_Required_To_Fix ON Part_Faults.part_fault_id = Skills_Required_To_Fix.part_fault_id
JOIN Skills ON Skills_Required_To_Fix.skill_id = Skills.skill_id
GROUP BY Parts.part_id, Parts.part_name
ORDER BY COUNT(Skills_Required_To_Fix.part_fault_id) DESC
LIMIT 1;
```

Reference:
```sql
SELECT T1.part_id ,  T1.part_name FROM Parts AS T1 JOIN Part_Faults AS T2 ON T1.part_id  =  T2.part_id JOIN Skills_Required_To_Fix AS T3 ON T2.part_fault_id  =  T3.part_fault_id GROUP BY T1.part_id ORDER BY count(*) DESC LIMIT 1
```

## 390. train-c942eff56be17e38

Source: mp3_sql/data/train_memory.jsonl line 390

Which types of policy are chosen by more than 2 customers? Give me the policy type codes.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Policy_Type_Code
FROM Policies
WHERE Customer_ID IN (
    SELECT Customer_ID
    FROM Claims_Documents
    WHERE Document_Type_Code = 'Claim_Document' AND Created_Date = '2023-04-01'
)
```

Reference:
```sql
SELECT policy_type_code FROM policies GROUP BY policy_type_code HAVING count(*)  >  2
```

## 391. train-14111abcb2e1a7d0

Source: mp3_sql/data/train_memory.jsonl line 391

What are the different account ids that have made financial transactions, as well as how many transactions correspond to each?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT 
    account_id,
    COUNT(*) AS transaction_count
FROM 
    Financial_Transactions
GROUP BY 
    account_id;
```

Reference:
```sql
SELECT account_id ,  count(*) FROM Financial_transactions GROUP BY account_id
```

## 392. train-3776a93f46398d8b

Source: mp3_sql/data/train_memory.jsonl line 392

What are the first names and last names of students with address in Wisconsin state?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Students.first_name, Students.last_name
FROM Students
JOIN Addresses ON Addresses.address_id = Students.address_id
WHERE Addresses.state_province_county = 'Wisconsin';
```

Reference:
```sql
SELECT T2.first_name ,  T2.last_name FROM Addresses AS T1 JOIN Students AS T2 ON T1.address_id  =  T2.address_id WHERE T1.state_province_county  =  "Wisconsin"
```

## 393. train-5da5df5fc8212e3f

Source: mp3_sql/data/train_memory.jsonl line 393

Select all the data from the products and each product's manufacturer.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Products.Name, Manufacturers.Code AS Manufacturer
FROM Products
JOIN Manufacturers ON Products.Code = Manufacturers.Code;
```

Reference:
```sql
SELECT * FROM products AS T1 JOIN Manufacturers AS T2 ON T1.manufacturer  =  T2.code
```

## 394. train-4d294d3f160bf551

Source: mp3_sql/data/train_memory.jsonl line 394

Show the name of the party that has at least two records.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT party.Party
FROM party
WHERE party.Party_ID IN (
    SELECT Party_ID
    FROM election
    GROUP BY Party_ID
    HAVING COUNT(*) >= 2
);
```

Reference:
```sql
SELECT Party FROM party GROUP BY Party HAVING COUNT(*)  >=  2
```

## 395. train-cd84fd0c8210c709

Source: mp3_sql/data/train_memory.jsonl line 395

Find the name and account balance of the customer whose name includes the letter ‘a’.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT customer.cust_name, customer.acc_bal
FROM customer
WHERE customer.cust_name LIKE '%a%';
```

Reference:
```sql
SELECT cust_name ,  acc_bal FROM customer WHERE cust_name LIKE '%a%'
```

## 396. train-76d3f62ba5fe19b6

Source: mp3_sql/data/train_memory.jsonl line 396

What are the average score and average staff number of all shops?

Structural comparison: JOIN: 3 -> 0

Draft:
```sql
SELECT AVG(happy_hour.Member.Total_amount) AS average_score,
       AVG(happy_hour_member.Member_ID) AS average_staff_number
FROM happy_hour_member
JOIN happy_hour ON happy_hour.HH_ID = happy_hour_member.HH_ID
JOIN member ON happy_hour.HH_ID = member.Member_ID
JOIN shop ON member.Member_ID = shop.Shop_ID;
```

Reference:
```sql
SELECT avg(num_of_staff) ,  avg(score) FROM shop
```

## 397. train-a7b63d843da0bf7a

Source: mp3_sql/data/train_memory.jsonl line 397

List all pilot names in ascending alphabetical order.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Name
FROM pilot
ORDER BY Name ASC;
```

Reference:
```sql
SELECT Name FROM pilot ORDER BY Name ASC
```

## 398. train-65127c58a2bbe712

Source: mp3_sql/data/train_memory.jsonl line 398

Show all party names and the number of members in each party.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT party.party_name, COUNT(member.Member_ID) AS member_count
FROM member
JOIN party ON member.Member_ID = party.Member_ID
GROUP BY party.party_name;
```

Reference:
```sql
SELECT T2.party_name ,  count(*) FROM Member AS T1 JOIN party AS T2 ON T1.party_id  =  T2.party_id GROUP BY T1.party_id
```

## 399. train-43621509eedfb6b8

Source: mp3_sql/data/train_memory.jsonl line 399

How many premises are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM Premises;
```

Reference:
```sql
SELECT count(*) FROM premises
```

## 400. train-b0d1437606df73fa

Source: mp3_sql/data/train_memory.jsonl line 400

List the total number of horses on farms in ascending order.

Structural comparison: GROUP BY: 1 -> 0; Aggregates: ['SUM'] -> []

Draft:
```sql
SELECT SUM(farm.Total_Horses) AS total_horses
FROM farm
WHERE farm.Farm_ID IN (
    SELECT Farm_ID
    FROM competition_record
    GROUP BY Farm_ID
    ORDER BY Rank ASC
);
```

Reference:
```sql
SELECT Total_Horses FROM farm ORDER BY Total_Horses ASC
```

## 401. train-afba9096dc8509b7

Source: mp3_sql/data/train_memory.jsonl line 401

Find the names of stadiums whose capacity is smaller than the average capacity.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT stadium.name
FROM stadium
WHERE stadium.Capacity < (
    SELECT AVG(stadium.Capacity)
    FROM stadium
);
```

Reference:
```sql
SELECT name FROM stadium WHERE capacity  <  (SELECT avg(capacity) FROM stadium)
```

## 402. train-093bca4853141ff7

Source: mp3_sql/data/train_memory.jsonl line 402

Find names and times of trains that run through stations for the local authority Chiltern.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT train.name, train.time
FROM train
JOIN station ON train.origin = station.station_id
JOIN station ON train.destination = station.station_id
WHERE station.network_name = 'Chiltern';
```

Reference:
```sql
SELECT t3.name ,  t3.time FROM station AS t1 JOIN route AS t2 ON t1.id  =  t2.station_id JOIN train AS t3 ON t2.train_id  =  t3.id WHERE t1.local_authority  =  "Chiltern"
```

## 403. train-5dbc428267ae8911

Source: mp3_sql/data/train_memory.jsonl line 403

Find the major that is studied by the most female students.

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Major
FROM Student
WHERE Sex = 'F'
ORDER BY Age DESC
LIMIT 1;
```

Reference:
```sql
SELECT Major FROM STUDENT WHERE Sex  =  "F" GROUP BY major ORDER BY count(*) DESC LIMIT 1
```

## 404. train-7882d91008a27082

Source: mp3_sql/data/train_memory.jsonl line 404

What is the season of the game which causes the player 'Walter Samuel' to get injured?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT game.Season
FROM injury_accident
JOIN game ON injury_accident.game_id = game.id
WHERE injury_accident.Player = 'Walter Samuel';
```

Reference:
```sql
SELECT T1.season FROM game AS T1 JOIN injury_accident AS T2 ON T1.id  =  T2.game_id WHERE T2.player  =  'Walter Samuel'
```

## 405. train-a5a2c400553158c2

Source: mp3_sql/data/train_memory.jsonl line 405

Return the text of tweets about the topic 'intern'.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT tweets.text
FROM tweets
JOIN user_profiles ON tweets.uid = user_profiles.uid
WHERE user_profiles.name = 'intern';
```

Reference:
```sql
SELECT text FROM tweets WHERE text LIKE '%intern%'
```

## 406. train-26fbd300bc0880e2

Source: mp3_sql/data/train_memory.jsonl line 406

List every album whose title starts with A in alphabetical order.

Structural comparison: ORDER BY: 0 -> 1

Draft:
```sql
SELECT albums.title
FROM albums
WHERE albums.title LIKE 'A%';
```

Reference:
```sql
SELECT title FROM albums WHERE title LIKE 'A%' ORDER BY title;
```

## 407. train-8877e969ccf7298a

Source: mp3_sql/data/train_memory.jsonl line 407

What are the names of shops that have more than a single kind of device in stock?

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; DISTINCT: 1 -> 0

Draft:
```sql
SELECT shop.Shop_Name
FROM shop
JOIN stock ON shop.Shop_ID = stock.Shop_ID
WHERE COUNT(DISTINCT device.Device_ID) > 1;
```

Reference:
```sql
SELECT T2.Shop_Name FROM stock AS T1 JOIN shop AS T2 ON T1.Shop_ID  =  T2.Shop_ID GROUP BY T1.Shop_ID HAVING COUNT(*)  >  1
```

## 408. train-6ff1809f8cee4083

Source: mp3_sql/data/train_memory.jsonl line 408

Show ids for the faculty members who don't advise any student.

Structural comparison: JOIN: 1 -> 0; GROUP BY: 1 -> 0; HAVING: 1 -> 0; Set operations: 0 -> 1; Negation: 2 -> 0

Draft:
```sql
SELECT Faculty.FacID
FROM Faculty
WHERE Faculty.FacID NOT IN (
    SELECT FacID
    FROM Faculty_Participates_in
    JOIN Participates_in ON Faculty_Participates_in.FacID = Participates_in.FacID
    GROUP BY Faculty_Participates_in.FacID
    HAVING Faculty_Participates_in.FacID = Faculty.FacID
    AND Faculty.Participates_in.actid = Participates_in.actid
    AND Participates_in.stuid IS NULL
    AND Participates_in.actid IS NOT NULL
);
```

Reference:
```sql
SELECT FacID FROM Faculty EXCEPT SELECT advisor FROM Student
```

## 409. train-1b1d185143e780ff

Source: mp3_sql/data/train_memory.jsonl line 409

What is the birthday of the staff member with first name as Janessa and last name as Sawayn?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT date_of_birth FROM Customers WHERE first_name = 'Janessa' AND last_name = 'Sawayn';
```

Reference:
```sql
SELECT date_of_birth FROM Staff WHERE first_name = "Janessa" AND last_name = "Sawayn";
```

## 410. train-a0e4994d1ebbd730

Source: mp3_sql/data/train_memory.jsonl line 410

What is the average latitude and longitude of the starting points of all trips?

Structural comparison: JOIN: 0 -> 1; Negation: 1 -> 0

Draft:
```sql
SELECT AVG(lat), AVG(long)
FROM trip
WHERE start_station_name IS NOT NULL
```

Reference:
```sql
SELECT avg(T1.lat) ,  avg(T1.long) FROM station AS T1 JOIN trip AS T2 ON T1.id  =  T2.start_station_id
```

## 411. train-3867462ccd08e8f4

Source: mp3_sql/data/train_memory.jsonl line 411

What is the total population for all the districts that have an area larger tahn the average city area?

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT SUM(district.City_Population) AS total_population
FROM district
WHERE district.City_Area > (
    SELECT AVG(store.City_Area)
    FROM store
    JOIN store_district ON store.Store_ID = store_district.Store_ID
    JOIN district ON store_district.District_ID = district.District_ID
);
```

Reference:
```sql
SELECT sum(city_population) FROM district WHERE city_area  >  (SELECT avg(city_area) FROM district)
```

## 412. train-00cb9d6e03b3c6d1

Source: mp3_sql/data/train_memory.jsonl line 412

What document type codes do we have?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Ref_Document_Types.document_type_code
FROM Ref_Document_Types;
```

Reference:
```sql
SELECT document_type_code FROM Ref_Document_Types;
```

## 413. train-b12bd9275e80db0b

Source: mp3_sql/data/train_memory.jsonl line 413

What are all the distinct participant ids who attended any events?

Structural comparison: JOIN: 2 -> 0; GROUP BY: 1 -> 0; DISTINCT: 0 -> 1; ORDER BY: 1 -> 0; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Participants.Participant_ID
FROM Participants
JOIN Participants_in_Events ON Participants.Participant_ID = Participants_in_Events.Participant_ID
JOIN Events ON Participants_in_Events.Event_ID = Events.Event_ID
GROUP BY Participants.Participant_ID
ORDER BY Participants.Participant_ID;
```

Reference:
```sql
SELECT count(DISTINCT participant_id) FROM participants_in_Events
```

## 414. train-fbc022474661e657

Source: mp3_sql/data/train_memory.jsonl line 414

Show all the locations where no cinema has capacity over 800.

Structural comparison: JOIN: 1 -> 0; LIMIT: 1 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT cinema.Location
FROM cinema
WHERE cinema.Cinema_ID IN (
    SELECT cinema.Cinema_ID
    FROM schedule
    JOIN cinema ON schedule.Cinema_ID = cinema.Cinema_ID
    WHERE schedule.Show_times_per_day < 800
) LIMIT 100;
```

Reference:
```sql
SELECT LOCATION FROM cinema EXCEPT SELECT LOCATION FROM cinema WHERE capacity  >  800
```

## 415. train-539be4f304e556bf

Source: mp3_sql/data/train_memory.jsonl line 415

Find the the customer details and id for the customers who had more than one policy.

Structural comparison: GROUP BY: 0 -> 1; HAVING: 0 -> 1; Negation: 2 -> 0; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Customers.Customer_Details, Customers.Customer_ID
FROM Customers
JOIN Customer_Policies ON Customers.Customer_ID = Customer_Policies.Customer_ID
WHERE Customer_Policies.Policy_Type_Code IS NOT NULL AND Customer_Policies.Policy_Type_Code != 'No_Policy';
```

Reference:
```sql
SELECT T1.customer_details ,  T1.customer_id FROM Customers AS T1 JOIN Customer_Policies AS T2 ON T1.Customer_id  =  T2.Customer_id GROUP BY T1.customer_id HAVING count(*)  >  1
```

## 416. train-ec7244fbb7621b8f

Source: mp3_sql/data/train_memory.jsonl line 416

find all dependent names who have a spouse relation with some employee.

Structural comparison: JOIN: 2 -> 0

Draft:
```sql
SELECT E.Essn, Dname
FROM dependent E
JOIN employee E1 ON E.Essn = E1.Super_ssn
JOIN department D ON E.Dno = D.Dnumber
WHERE E.Relationship = 'spouse' AND E1.Salary > 0;
```

Reference:
```sql
SELECT Dependent_name FROM dependent WHERE relationship  =  'Spouse'
```

## 417. train-56a77660fb819e43

Source: mp3_sql/data/train_memory.jsonl line 417

What are the names of entrepreneurs and their corresponding investors, ordered descending by the amount of money requested?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Entrepreneurs.Name, Investors.Investor
FROM entrepreneur
JOIN people ON entrepreneur.People_ID = people.People_ID
ORDER BY entrepreneur.Money_Requested DESC;
```

Reference:
```sql
SELECT T2.Name ,  T1.Company FROM entrepreneur AS T1 JOIN people AS T2 ON T1.People_ID  =  T2.People_ID ORDER BY T1.Money_Requested
```

## 418. train-0f67e28e8661487c

Source: mp3_sql/data/train_memory.jsonl line 418

What are the names and sum of checking and savings balances for accounts with savings balances higher than the average savings balance?

Structural comparison: GROUP BY: 1 -> 0; Aggregates: ['SUM', 'AVG'] -> ['avg']

Draft:
```sql
SELECT name, SUM(balance) AS total_savings_balance
FROM ACCOUNTS
JOIN SAVINGS ON ACCOUNTS.custid = SAVINGS.custid
JOIN ACCOUNTS ON ACCOUNTS.custid = SAVINGS.custid
WHERE SAVINGS.balance > (SELECT AVG(balance) FROM SAVINGS)
GROUP BY ACCOUNTS.custid, name;
```

Reference:
```sql
SELECT T1.name ,  T2.balance + T3.balance FROM accounts AS T1 JOIN checking AS T2 ON T1.custid  =  T2.custid JOIN savings AS T3 ON T1.custid  =  T3.custid WHERE T3.balance  >  (SELECT avg(balance) FROM savings)
```

## 419. train-f8a5fadb81cd441b

Source: mp3_sql/data/train_memory.jsonl line 419

What is the attribute data type of the attribute with name "Green"?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT attribute_data_type FROM Catalog_Contents_Additional_Attribute WHERE attribute_name = 'Green';
```

Reference:
```sql
SELECT attribute_data_type FROM Attribute_Definitions WHERE attribute_name  =  "Green"
```

## 420. train-0b18dff5e19acf72

Source: mp3_sql/data/train_memory.jsonl line 420

Find the number of items without any review.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) FROM item WHERE i_id NOT IN (SELECT i_id FROM review);
```

Reference:
```sql
SELECT count(*) FROM item WHERE i_id NOT IN (SELECT i_id FROM review)
```

## 421. train-31875d1f7227abd2

Source: mp3_sql/data/train_memory.jsonl line 421

Find the average ram mib size of the chip models that are never used by any phone.

Structural comparison: Negation: 2 -> 1

Draft:
```sql
SELECT AVG(chip_model.RAM_MiB)
FROM chip_model
WHERE chip_model.Model_name NOT IN (
    SELECT Hardware_Model_name
    FROM phone
    WHERE phone.Date IS NULL
) AND chip_model.Model_name NOT IN (
    SELECT Model_name
    FROM chip_model
    WHERE chip_model.Launch_year IS NULL
);
```

Reference:
```sql
SELECT avg(RAM_MiB) FROM chip_model WHERE model_name NOT IN (SELECT chip_model FROM phone)
```

## 422. train-3002a73d4254f758

Source: mp3_sql/data/train_memory.jsonl line 422

What are all the employee ids and the names of the countries in which they work?

Structural comparison: JOIN: 1 -> 3

Draft:
```sql
SELECT employees.EMPLOYEE_ID, countries.COUNTRY_NAME
FROM employees
JOIN countries ON employees.COUNTRY_ID = countries.COUNTRY_ID;
```

Reference:
```sql
SELECT T1.employee_id ,  T4.country_name FROM employees AS T1 JOIN departments AS T2 ON T1.department_id  =  T2.department_id JOIN locations AS T3 ON T2.location_id  =  T3.location_id JOIN countries AS T4 ON T3.country_id  =  T4.country_id
```

## 423. train-0734d10a6ad1f315

Source: mp3_sql/data/train_memory.jsonl line 423

How many policies are listed for the customer named "Dayana Robel"?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(*) FROM Customers_Policies WHERE Customer_ID = (SELECT Customer_ID FROM Customers WHERE Customer_name = 'Dayana Robel');
```

Reference:
```sql
SELECT count(*) FROM customers AS t1 JOIN customers_policies AS t2 ON t1.customer_id  =  t2.customer_id WHERE t1.customer_name  =  "Dayana Robel"
```

## 424. train-0435b2ae58fc2b0a

Source: mp3_sql/data/train_memory.jsonl line 424

What are the codes of the locations with at least three documents?

Structural comparison: JOIN: 1 -> 0; GROUP BY: 0 -> 1; HAVING: 0 -> 1

Draft:
```sql
SELECT Document_Locations.Location_Code
FROM All_Documents
JOIN Documents_to_be_Destroyed ON All_Documents.Document_ID = Documents_to_be_Destroyed.Document_ID
WHERE Documents_to_be_Destroyed.Planned_Destruction_Date >= (SELECT Date_in_Locaton_To FROM Ref_Calendar)
  AND Documents_to_be_Destroyed.Actual_Destruction_Date >= (SELECT Date_in_Location_From FROM Ref_Calendar)
  AND COUNT(*) >= 3;
```

Reference:
```sql
SELECT location_code FROM Document_locations GROUP BY location_code HAVING count(*)  >=  3
```

## 425. train-92106dc1eafbabac

Source: mp3_sql/data/train_memory.jsonl line 425

Which problems were reported before the date of any problem reported by the staff Lysanne Turcotte? Give me the ids of the problems.

Structural comparison: JOIN: 0 -> 2; Aggregates: [] -> ['min']

Draft:
```sql
SELECT problem_id
FROM Problems
WHERE reported_by_staff_id = (SELECT staff_id FROM Staff WHERE staff_first_name = 'Lysanne Turcotte' AND staff_last_name = 'Turcotte');
```

Reference:
```sql
SELECT T1.problem_id FROM problems AS T1 JOIN staff AS T2 ON T1.reported_by_staff_id = T2.staff_id WHERE date_problem_reported  <  ( SELECT min(date_problem_reported) FROM problems AS T3 JOIN staff AS T4 ON T3.reported_by_staff_id = T4.staff_id WHERE T4.staff_first_name = "Lysanne" AND T4.staff_last_name = "Turcotte" )
```

## 426. train-581e6a4d883a1eef

Source: mp3_sql/data/train_memory.jsonl line 426

Return the names of products that have had complaints filed by the customer who has filed the fewest complaints.

Structural comparison: GROUP BY: 0 -> 1; DISTINCT: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT Products.product_name
FROM Customers
JOIN Complaints ON Customers.customer_id = Complaints.customer_id
JOIN Products ON Products.product_id = Complaints.product_id
WHERE Complaints.complaint_type_code = 'Product' AND Complaints.complaint_status_code = 'Closed'
ORDER BY Complaints.complaint_type_code = 'Product' AND Complaints.complaint_status_code = 'Closed' ASC
LIMIT 1;
```

Reference:
```sql
SELECT DISTINCT t1.product_name FROM products AS t1 JOIN complaints AS t2 ON t1.product_id  =  t2.product_id JOIN customers AS t3 GROUP BY t3.customer_id ORDER BY count(*) LIMIT 1
```

## 427. train-b56da9135c34af69

Source: mp3_sql/data/train_memory.jsonl line 427

What is the name of the project that requires the fewest number of hours, and the names of the scientists assigned to it?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Projects.Name, Scientists.Name
FROM AssignedTo
JOIN Projects ON AssignedTo.Project = Projects.Code
JOIN Scientists ON AssignedTo.Scientist = Scientists.SSN
WHERE Projects.Hours = (SELECT MIN(Hours) FROM Projects);
```

Reference:
```sql
SELECT T2.name ,  T3.name FROM assignedto AS T1 JOIN projects AS T2 ON T1.project  =  T2.code JOIN scientists AS T3 ON T1.scientist  =  T3.SSN WHERE T2.hours  =  (SELECT min(hours) FROM projects)
```

## 428. train-41ece4cbb7cf957d

Source: mp3_sql/data/train_memory.jsonl line 428

Show the names of members and the dates of performances they attended in descending order of attendance of the performances.

Structural comparison: Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT member.Name, performance.Date
FROM member
JOIN member_attendance ON member.Member_ID = member_attendance.Member_ID
JOIN performance ON member_attendance.Performance_ID = performance.Performance_ID
WHERE performance.Attendance >= (SELECT MAX(Attendance) FROM member_attendance)
ORDER BY performance.Date DESC;
```

Reference:
```sql
SELECT T2.Name ,  T3.Date FROM member_attendance AS T1 JOIN member AS T2 ON T1.Member_ID  =  T2.Member_ID JOIN performance AS T3 ON T1.Performance_ID  =  T3.Performance_ID ORDER BY T3.Attendance DESC
```

## 429. train-a42431039bf78269

Source: mp3_sql/data/train_memory.jsonl line 429

Tell me the location of the club "Hopkins Student Enterprises".

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT Club.ClubLocation
FROM Club
JOIN Member_of_club ON Club.ClubID = Member_of_club.ClubID
WHERE Club.ClubName = 'Hopkins Student Enterprises';
```

Reference:
```sql
SELECT clublocation FROM club WHERE clubname  =  "Hopkins Student Enterprises"
```

## 430. train-25601a1c48b6dff8

Source: mp3_sql/data/train_memory.jsonl line 430

How many camera lenses are not used in taking any photos?

Structural comparison: JOIN: 2 -> 0; DISTINCT: 1 -> 0

Draft:
```sql
SELECT COUNT(DISTINCT camera_lens.id) 
FROM camera_lens 
WHERE camera_lens.id NOT IN (
    SELECT photos.camera_lens_id 
    FROM photos 
    JOIN mountain ON photos.mountain_id = mountain.id 
    JOIN camera_lens ON photos.camera_lens_id = camera_lens.id
);
```

Reference:
```sql
SELECT count(*) FROM camera_lens WHERE id NOT IN ( SELECT camera_lens_id FROM photos )
```

## 431. train-93b46169237e52db

Source: mp3_sql/data/train_memory.jsonl line 431

What are the id of students who registered courses or attended courses?

Structural comparison: Set operations: 0 -> 1

Draft:
```sql
SELECT Student_Course_Registrations.student_id
FROM Student_Course_Registrations
WHERE Student_Course_Registrations.student_id IN (
    SELECT Student_Course_Attendance.student_id
    FROM Student_Course_Attendance
    WHERE Student_Course_Attendance.student_id IN (
        SELECT Student_Course_Registrations.student_id
        FROM Student_Course_Registrations
        WHERE Student_Course_Registrations.student_id IN (
            SELECT Student_Course_Attendance.student_id
            FROM Student_Course_Attendance
            WHERE Student_Course_Attendance.student_id IN (
                SELECT Student_Course_Registrations.student_id
                FROM Student_Course_Registrations
                WHERE Student_Course_Registrations.student_id IN (
                    SELECT Student_Course_Attendance.student_id
                    FROM Student_Course_Attendance
                    WHERE Student_Course_Attendance.student_id IN (
                        SELECT Student_Course_Registrations.student_id
                        FROM Student_Course_Registrations
                        WHERE Student_Course_Registrations.student_id IN (
                            SELECT Student_Course_Attendance.student_id
                            FROM Student_Course_Attendance
                            WHERE Student_Course_Attendance.student_id IN (
                                SELECT Student_Course_Registrations.student_id
                                FROM Student_Course_Registrations
                                WHERE Student_Course_Registrations.student_id IN (
                                    SELECT Student_Course_Attendance.student_id
                                    FROM Student_Course_Attendance
                                    WHERE Student_Course_Attendance.student_id IN (
                                        SELECT Student_Course_Registrations.student_id
                                        FROM Student_Course_Registrations
                                        WHERE Student_Course_Registrations.student_id IN (
                                            SELECT Student_Course_Attendance.student_id
                                            FROM Student_Course_Attendance
                                            WHERE Student_Course_Attendance.student_id IN (
                                                SELECT Student_Course_Registrations.student_id
                                                FROM Student_Course_Registr
```

Reference:
```sql
SELECT student_id FROM student_course_registrations UNION SELECT student_id FROM student_course_attendance
```

## 432. train-966358d49fd47f11

Source: mp3_sql/data/train_memory.jsonl line 432

find the name of driver who is driving the school bus with the longest working history.

Structural comparison: JOIN: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT Name
FROM driver
WHERE Years_Working = (SELECT MAX(Years_Working) FROM school_bus);
```

Reference:
```sql
SELECT t1.name FROM driver AS t1 JOIN school_bus AS t2 ON t1.driver_id  =  t2.driver_id ORDER BY years_working DESC LIMIT 1
```

## 433. train-0e496bf9efc1c931

Source: mp3_sql/data/train_memory.jsonl line 433

Show the name and number of employees for the departments managed by heads whose temporary acting value is 'Yes'?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT head.name, management.Num_Employees
FROM head
JOIN management ON head.head_ID = management.department_ID
WHERE management.temporary_acting = 'Yes';
```

Reference:
```sql
SELECT T1.name ,  T1.num_employees FROM department AS T1 JOIN management AS T2 ON T1.department_id  =  T2.department_id WHERE T2.temporary_acting  =  'Yes'
```

## 434. train-f1e1cde7301124d4

Source: mp3_sql/data/train_memory.jsonl line 434

Show the name and date for each race and its track name.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT race.Name, race.Date, track.Name
FROM race
JOIN track ON race.Track_ID = track.Track_ID;
```

Reference:
```sql
SELECT T1.name ,  T1.date ,  T2.name FROM race AS T1 JOIN track AS T2 ON T1.track_id  =  T2.track_id
```

## 435. train-bb4b4044deef1c16

Source: mp3_sql/data/train_memory.jsonl line 435

What are the names of technicians and the machine series that they repair?

Structural comparison: JOIN: 3 -> 2

Draft:
```sql
SELECT repair.name, machine.machine_series
FROM repair
JOIN repair_assignment ON repair.repair_ID = repair_assignment.repair_ID
JOIN technician ON repair_assignment.technician_id = technician.technician_id
JOIN machine ON repair_assignment.machine_ID = machine.Machine_ID;
```

Reference:
```sql
SELECT T3.Name ,  T2.Machine_series FROM repair_assignment AS T1 JOIN machine AS T2 ON T1.machine_id  =  T2.machine_id JOIN technician AS T3 ON T1.technician_ID  =  T3.technician_ID
```

## 436. train-b74a718b452e7047

Source: mp3_sql/data/train_memory.jsonl line 436

What are the names of all movies that were created after the most recent Steven Spielberg film?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT m.title
FROM Movie m
JOIN Rating r ON m.mID = r.mID
WHERE r.ratingDate > (
    SELECT MAX(ratingDate) FROM Rating r
    WHERE r.stars > 9
)
AND m.director = 'Steven Spielberg';
```

Reference:
```sql
SELECT title FROM Movie WHERE YEAR  >  (SELECT max(YEAR) FROM Movie WHERE director  =  "Steven Spielberg")
```

## 437. train-d785a3fb3f3b9f51

Source: mp3_sql/data/train_memory.jsonl line 437

Return the duration of the actor with the greatest age.

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT Duration FROM actor WHERE age = (SELECT MAX(age) FROM actor);
```

Reference:
```sql
SELECT Duration FROM actor ORDER BY Age DESC LIMIT 1
```

## 438. train-296b25842ec56d11

Source: mp3_sql/data/train_memory.jsonl line 438

What is the velocity of the pilot named 'Thompson'?

Structural comparison: JOIN: 1 -> 0; Aggregates: [] -> ['avg']

Draft:
```sql
SELECT flight.Velocity AS pilot_velocity FROM flight INNER JOIN operate_company ON flight.airport_id = operate_company.id WHERE operate_company.name = 'Thompson';
```

Reference:
```sql
SELECT avg(velocity) FROM flight WHERE pilot  =  'Thompson'
```

## 439. train-17aa11fecd41f49b

Source: mp3_sql/data/train_memory.jsonl line 439

What are the nations that have more than two ships?

Structural comparison: Negation: 9 -> 0

Draft:
```sql
SELECT Nation
FROM ship
WHERE Tonnage IS NOT NULL
  AND (Mission.Location IS NOT NULL OR Mission.Fate IS NOT NULL)
  AND (Mission.Code IS NOT NULL OR Mission.Speed_knots IS NOT NULL)
  AND Mission.Launched_Year IS NOT NULL
  AND Mission.Fate IS NOT NULL
  AND Mission.Speed_knots IS NOT NULL
  AND Mission.Location IS NOT NULL
GROUP BY Nation
HAVING COUNT(Mission.Location) > 2;
```

Reference:
```sql
SELECT Nationality FROM ship GROUP BY Nationality HAVING COUNT(*)  >  2
```

## 440. train-f61c4c324f6d6059

Source: mp3_sql/data/train_memory.jsonl line 440

Show the prices of the products named "Dining" or "Trading Policy".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Products.Product_Price
FROM Products
WHERE Product_Name = 'Dining' OR Product_Name = 'Trading Policy';
```

Reference:
```sql
SELECT Product_Price FROM Products WHERE Product_Name  =  "Dining" OR Product_Name  =  "Trading Policy"
```

## 441. train-63a2cd8822ffffe6

Source: mp3_sql/data/train_memory.jsonl line 441

How many residents does each property have? List property id and resident count.

Structural comparison: JOIN: 11 -> 1

Draft:
```sql
SELECT Properties.property_id, COUNT(Residents.resident_id) AS resident_count
FROM Customers.customer_id
JOIN Customer_Events.customer_id
JOIN Customers.customer_details
JOIN Customer_Event_Notes.customer_event_id
JOIN Customer_Event_Notes.service_type_code
JOIN Customer_Event_Notes.resident_id
JOIN Customer_Event_Notes.property_id
JOIN Properties.property_id
JOIN Residents.resident_id
JOIN Residents.property_id
JOIN Residents.date_moved_in
JOIN Residents.date_moved_out
GROUP BY Properties.property_id;
```

Reference:
```sql
SELECT T1.property_id ,  count(*) FROM properties AS T1 JOIN residents AS T2 ON T1.property_id  =  T2.property_id GROUP BY T1.property_id
```

## 442. train-2f1c987188d754c5

Source: mp3_sql/data/train_memory.jsonl line 442

What are the titles and studios of films that have been produced by a studio whose name contains "Universal"?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT film.Title, film.Studio
FROM film
JOIN film_market_estimation ON film.Film_ID = film_market_estimation.Film_ID
WHERE film_market_estimation.Type = 'Studio' AND film_market_estimation.Market_ID IN (
    SELECT Market_ID
    FROM market
    WHERE Country LIKE '%Universal%'
);
```

Reference:
```sql
SELECT title ,  Studio FROM film WHERE Studio LIKE "%Universal%"
```

## 443. train-afc4150a7af145f9

Source: mp3_sql/data/train_memory.jsonl line 443

What is the winery at which the wine with the highest score was made?

Structural comparison: ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT wine.Winery
FROM wine
WHERE wine.Score = (SELECT MAX(wine.Score) FROM wine);
```

Reference:
```sql
SELECT Winery FROM WINE ORDER BY SCORE LIMIT 1
```

## 444. train-cde4cd066a46dc38

Source: mp3_sql/data/train_memory.jsonl line 444

What are the names of enzymes in the medicine named 'Amisulpride' that can serve as an 'inhibitor'?

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT enzyme.name
FROM enzyme
JOIN medicine_enzyme_interaction ON enzyme.id = medicine_enzyme_interaction.enzyme_id
WHERE medicine_id = (SELECT id FROM medicine WHERE name = 'Amisulpride') AND interaction_type = 'inhibitor';
```

Reference:
```sql
SELECT T1.name FROM enzyme AS T1 JOIN medicine_enzyme_interaction AS T2 ON T1.id  =  T2.enzyme_id JOIN medicine AS T3 ON T2.medicine_id  =  T3.id WHERE T3.name  =  'Amisulpride' AND T2.interaction_type  =  'inhibitor'
```

## 445. train-322ca4e227c12f9d

Source: mp3_sql/data/train_memory.jsonl line 445

Return the highest acc percent across all basketball matches.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT ACC_Percent
FROM basketball_match
ORDER BY ACC_Percent DESC
LIMIT 1;
```

Reference:
```sql
SELECT acc_percent FROM basketball_match ORDER BY acc_percent DESC LIMIT 1
```

## 446. train-450172906b35f9f1

Source: mp3_sql/data/train_memory.jsonl line 446

What are the names and capitals of each country?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Country_name, Capital
FROM country;
```

Reference:
```sql
SELECT Country_name ,  Capital FROM country
```

## 447. train-0364a71934f98011

Source: mp3_sql/data/train_memory.jsonl line 447

Which parties have more than 20 hosts? Give me the host names for these parties.

Structural comparison: JOIN: 1 -> 2

Draft:
```sql
SELECT host.Name
FROM host
JOIN party_host ON host.Host_ID = party_host.Host_ID
WHERE party_host.Is_Main_in_Charge = TRUE
AND party_host.Number_of_hosts > 20;
```

Reference:
```sql
SELECT T2.Name FROM party_host AS T1 JOIN HOST AS T2 ON T1.Host_ID  =  T2.Host_ID JOIN party AS T3 ON T1.Party_ID  =  T3.Party_ID WHERE T3.Number_of_hosts  >  20
```

## 448. train-010a7509b636e1ba

Source: mp3_sql/data/train_memory.jsonl line 448

Count the number of authors.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS authors
FROM Authors
```

Reference:
```sql
SELECT count(*) FROM authors
```

## 449. train-f239b0cc60061b24

Source: mp3_sql/data/train_memory.jsonl line 449

How many companies are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(*) AS num_companies
FROM Companies;
```

Reference:
```sql
SELECT count(*) FROM Companies
```

## 450. train-cea2e824eb091b3f

Source: mp3_sql/data/train_memory.jsonl line 450

Find the first name and age of the students who are playing both Football and Lacrosse.

Structural comparison: JOIN: 2 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT Student.Fname, Student.Age
FROM Student
JOIN Plays_Games ON Student.StuID = Plays_Games.StuID
JOIN SportsInfo ON Student.StuID = SportsInfo.StuID
WHERE SportsInfo.SportName IN ('Football', 'Lacrosse');
```

Reference:
```sql
SELECT fname ,  age FROM Student WHERE StuID IN (SELECT StuID FROM Sportsinfo WHERE SportName  =  "Football" INTERSECT SELECT StuID FROM Sportsinfo WHERE SportName  =  "Lacrosse")
```

## 451. train-fd3a071c2f3e3c00

Source: mp3_sql/data/train_memory.jsonl line 451

List the authors of submissions in ascending order of scores.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Author, Scores
FROM submission
ORDER BY Scores ASC;
```

Reference:
```sql
SELECT Author FROM submission ORDER BY Scores ASC
```

## 452. train-3f6976a7d7b323b6

Source: mp3_sql/data/train_memory.jsonl line 452

Show all allergy types and the number of allergies in each type.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AllergyType, COUNT(*) AS Number_of_allergies
FROM Has_Allergy
GROUP BY AllergyType;
```

Reference:
```sql
SELECT allergytype ,  count(*) FROM Allergy_type GROUP BY allergytype
```

## 453. train-4171b79830673f34

Source: mp3_sql/data/train_memory.jsonl line 453

List the publication dates of publications with 3 lowest prices.

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT publication.Publication_Date
FROM publication
JOIN book ON publication.Book_ID = book.Book_ID
WHERE publication.Price < (SELECT Price FROM publication ORDER BY Price LIMIT 3)
```

Reference:
```sql
SELECT Publication_Date FROM publication ORDER BY Price ASC LIMIT 3
```

## 454. train-2c2b8b331757e885

Source: mp3_sql/data/train_memory.jsonl line 454

What are all locations of train stations?

Structural comparison: JOIN: 1 -> 0; DISTINCT: 0 -> 1

Draft:
```sql
SELECT train_station.Location
FROM train_station
JOIN station ON train_station.Station_ID = station.Station_ID;
```

Reference:
```sql
SELECT DISTINCT LOCATION FROM station
```

## 455. train-b0240ed6bf78de17

Source: mp3_sql/data/train_memory.jsonl line 455

What is all the information about all people?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT candidate.People_ID, candidate.Poll_Source, candidate.Date, candidate.Support_rate, candidate.Consider_rate, candidate.Oppose_rate, candidate.Unsure_rate
FROM candidate
JOIN people ON candidate.People_ID = people.People_ID;
```

Reference:
```sql
SELECT * FROM people
```

## 456. train-6134c591a55b5282

Source: mp3_sql/data/train_memory.jsonl line 456

Find the average room count of the apartments that have the "Studio" type code.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT AVG(room_count) AS average_room_count
FROM Apartments
WHERE apt_type_code = 'Studio';
```

Reference:
```sql
SELECT avg(room_count) FROM Apartments WHERE apt_type_code  =  "Studio"
```

## 457. train-6cfd83986b9abbd6

Source: mp3_sql/data/train_memory.jsonl line 457

What is the id of every employee who has at least a salary of  100000?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT employee.eid
FROM employee
WHERE employee.salary >= 100000;
```

Reference:
```sql
SELECT eid FROM Employee WHERE salary  >  100000
```

## 458. train-6df0b1b3ba1c615d

Source: mp3_sql/data/train_memory.jsonl line 458

For each airport name, how many routes start at that airport?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT airports.name, COUNT(routes.rid) AS route_count
FROM airports
JOIN routes ON airports.apid = routes.dst_apid
GROUP BY airports.name;
```

Reference:
```sql
SELECT count(*) ,  T1.name FROM airports AS T1 JOIN routes AS T2 ON T1.apid  =  T2.src_apid GROUP BY T1.name
```

## 459. train-09fe9adcd214d2fd

Source: mp3_sql/data/train_memory.jsonl line 459

Show the parties that have both representatives in New York state and representatives in Pennsylvania state.

Structural comparison: JOIN: 2 -> 0; Set operations: 0 -> 1

Draft:
```sql
SELECT r.State, p.State
FROM election e
JOIN representative r ON e.Representative_ID = r.Representative_ID
JOIN representative p ON e.Representative_ID = p.Representative_ID
WHERE r.State = 'New York' AND p.State = 'Pennsylvania';
```

Reference:
```sql
SELECT Party FROM representative WHERE State  =  "New York" INTERSECT SELECT Party FROM representative WHERE State  =  "Pennsylvania"
```

## 460. train-f65a353ba85a37d8

Source: mp3_sql/data/train_memory.jsonl line 460

Show the names of phones and the districts of markets they are on.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT phone.Name, market.District
FROM phone
JOIN phone_market ON phone.Phone_ID = phone_market.Phone_ID
JOIN market ON phone_market.Market_ID = market.Market_ID;
```

Reference:
```sql
SELECT T3.Name ,  T2.District FROM phone_market AS T1 JOIN market AS T2 ON T1.Market_ID  =  T2.Market_ID JOIN phone AS T3 ON T1.Phone_ID  =  T3.Phone_ID
```

## 461. train-fa814bc2f05c4257

Source: mp3_sql/data/train_memory.jsonl line 461

Find the total number of instructors who teach a course in the Spring 2010 semester.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS total_instructors
FROM instructor
WHERE semester = 'Spring' AND year = 2010;
```

Reference:
```sql
SELECT COUNT (DISTINCT ID) FROM teaches WHERE semester  =  'Spring' AND YEAR  =  2010
```

## 462. train-0c77d4ce6054661e

Source: mp3_sql/data/train_memory.jsonl line 462

What are the account details with the largest value or with value having char '5' in it?

Structural comparison: Set operations: 0 -> 1; Aggregates: [] -> ['max']

Draft:
```sql
SELECT Account_Details
FROM Accounts
WHERE Account_Details LIKE '%5%';
```

Reference:
```sql
SELECT max(Account_details) FROM Accounts UNION SELECT Account_details FROM Accounts WHERE Account_details LIKE "%5%"
```

## 463. train-cab43443de66803a

Source: mp3_sql/data/train_memory.jsonl line 463

What is the full name of the staff member who has rented a film to a customer with the first name April and the last name Burns?

Structural comparison: JOIN: 8 -> 2; DISTINCT: 0 -> 1

Draft:
```sql
SELECT staff.first_name, staff.last_name
FROM staff
JOIN customer ON customer.customer_id = staff.customer_id
JOIN inventory ON inventory.inventory_id = film_id
JOIN rental ON rental.inventory_id = inventory.inventory_id
JOIN film ON film.film_id = rental.film_id
JOIN film_actor ON film_actor.film_id = film.film_id
JOIN film_category ON film_category.film_id = film.film_id
JOIN category ON film_category.category_id = category.category_id
JOIN language ON language.language_id = film.language_id
WHERE customer.first_name = 'April' AND customer.last_name = 'Burns';
```

Reference:
```sql
SELECT DISTINCT T1.first_name ,  T1.last_name FROM staff AS T1 JOIN rental AS T2 ON T1.staff_id  =  T2.staff_id JOIN customer AS T3 ON T2.customer_id  =  T3.customer_id WHERE T3.first_name  =  'APRIL' AND T3.last_name  =  'BURNS'
```

## 464. train-653d8d6d7efce13e

Source: mp3_sql/data/train_memory.jsonl line 464

What are names of patients who made an appointment?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT Patient.Name
FROM Appointment
JOIN Patient ON Appointment.Patient = Patient.SSN;
```

Reference:
```sql
SELECT name FROM appointment AS T1 JOIN patient AS T2 ON T1.patient  =  T2.ssn
```

## 465. train-0b66b4f4ef440dc5

Source: mp3_sql/data/train_memory.jsonl line 465

Tell me the name of the staff in charge of the attraction called "US museum".

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT Name
FROM Staff
WHERE Tourist_Attraction_ID = (
    SELECT Tourist_Attraction_ID
    FROM Tourist_Attractions
    WHERE Attraction_Type_Code = 'Museum' AND Location_ID = (
        SELECT Location_ID
        FROM Locations
        WHERE Location_Name = 'US museum'
    )
);
```

Reference:
```sql
SELECT T1.Name FROM STAFF AS T1 JOIN TOURIST_ATTRACTIONS AS T2 ON T1.Tourist_Attraction_ID  =  T2.Tourist_Attraction_ID WHERE T2.Name  =  "US museum"
```

## 466. train-c391c1649fc5a0f7

Source: mp3_sql/data/train_memory.jsonl line 466

What was the most popular position at tryouts?

Structural comparison: GROUP BY: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT pPos
FROM Tryout
ORDER BY pPos ASC
LIMIT 1;
```

Reference:
```sql
SELECT pPos FROM tryout GROUP BY pPos ORDER BY count(*) DESC LIMIT 1
```

## 467. train-35c758cd23d51deb

Source: mp3_sql/data/train_memory.jsonl line 467

How many students enrolled in class ACCT-211?

Structural comparison: JOIN: 0 -> 1

Draft:
```sql
SELECT COUNT(*) AS STUDENTS_ENROLLED
FROM ENROLL
WHERE CLASS_CODE = 'ACCT-211';
```

Reference:
```sql
SELECT count(*) FROM CLASS AS T1 JOIN enroll AS T2 ON T1.class_code  =  T2.class_code WHERE T1.crs_code  =  'ACCT-211'
```

## 468. train-359e5cadcc5fc451

Source: mp3_sql/data/train_memory.jsonl line 468

How many people in total can stay in the modern rooms of this inn?

Structural comparison: JOIN: 1 -> 0

Draft:
```sql
SELECT SUM(adults + kids) AS total_people
FROM Reservations
JOIN Rooms ON Reservations.Room = Rooms.RoomId
WHERE Rooms.roomName = 'modern';
```

Reference:
```sql
SELECT sum(maxOccupancy) FROM Rooms WHERE decor  =  'modern';
```

## 469. train-83a9fa1e6cece7e0

Source: mp3_sql/data/train_memory.jsonl line 469

List from which date and to which date these staff work: project staff of the project which hires the most staffs

Structural comparison: JOIN: 21 -> 0; GROUP BY: 0 -> 1; ORDER BY: 0 -> 1; LIMIT: 0 -> 1; Set operations: 0 -> 1; Aggregates: [] -> ['count']

Draft:
```sql
SELECT project_id, date_to
FROM Project_Staff
WHERE project_id IN (
    SELECT project_id
    FROM Projects
    JOIN Organisation_Types ON Projects.organisation_id = Organisations.organisation_type
    JOIN Organisation_Types ON Projects.organisation_id = Organisations.organisation_type
    JOIN Organisation_Types ON Projects.organisation_id = Organisations.organisation_type
    JOIN Projects ON Projects.project_id = Project_Outcomes.project_id
    JOIN Research_Outcomes ON Project_Outcomes.outcome_code = Research_Outcomes.outcome_code
    JOIN Staff_Roles ON Project_Outcomes.outcome_code = Research_Outcomes.outcome_code
    JOIN Projects ON Project_Outcomes.project_id = Projects.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Projects ON Project_Outcomes.project_id = Projects.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON Project_Outcomes.project_id = Project_Staff.project_id
    JOIN Project_Staff ON
```

Reference:
```sql
SELECT date_from ,  date_to FROM Project_Staff WHERE project_id IN( SELECT project_id FROM Project_Staff GROUP BY project_id ORDER BY count(*) DESC LIMIT 1 ) UNION SELECT date_from ,  date_to FROM Project_Staff WHERE role_code  =  'leader'
```

## 470. train-865681217053c817

Source: mp3_sql/data/train_memory.jsonl line 470

Show the distinct leader names of colleges associated with members from country "Canada".

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT DISTINCT college.Leader_Name
FROM member
JOIN college ON member.College_ID = college.College_ID
WHERE member.Country = 'Canada';
```

Reference:
```sql
SELECT DISTINCT T1.Leader_Name FROM college AS T1 JOIN member AS T2 ON T1.College_ID  =  T2.College_ID WHERE T2.Country  =  "Canada"
```

## 471. train-42e0fe2c67509a9e

Source: mp3_sql/data/train_memory.jsonl line 471

What are the course names, ordered by credits?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT CName
FROM Course
ORDER BY Credits;
```

Reference:
```sql
SELECT CName FROM COURSE ORDER BY Credits
```

## 472. train-422d584400e5145f

Source: mp3_sql/data/train_memory.jsonl line 472

List the distinct police forces of counties whose location is not on east side.

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT Police_force
FROM county_public_safety
WHERE Location NOT IN ('East Side');
```

Reference:
```sql
SELECT DISTINCT Police_force FROM county_public_safety WHERE LOCATION != "East"
```

## 473. train-f5113ff306837dfc

Source: mp3_sql/data/train_memory.jsonl line 473

What are the first name and last name of all the teachers?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT FirstName, LastName
FROM list;
```

Reference:
```sql
SELECT DISTINCT firstname ,  lastname FROM teachers
```

## 474. train-d8cfb2b2b6dd01dd

Source: mp3_sql/data/train_memory.jsonl line 474

Show all cities without a branch having more than 100 memberships.

Structural comparison: Set operations: 0 -> 1; Negation: 1 -> 0; Aggregates: ['MAX'] -> []

Draft:
```sql
SELECT City
FROM branch
WHERE Branch_ID NOT IN (
    SELECT Branch_ID
    FROM membership_register_branch
    WHERE Register_Year = (SELECT Year FROM purchase WHERE Year = (SELECT MAX(Year) FROM purchase))
    AND membership_amount <= 100
);
```

Reference:
```sql
SELECT city FROM branch EXCEPT SELECT city FROM branch WHERE membership_amount  >  100
```

## 475. train-aa2dc563d37f5423

Source: mp3_sql/data/train_memory.jsonl line 475

Show theme and year for all exhibitions in an descending order of ticket price.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT exhibition.Theme, exhibition.Year
FROM exhibition
ORDER BY exhibition.Ticket_Price DESC;
```

Reference:
```sql
SELECT theme ,  YEAR FROM exhibition ORDER BY ticket_price DESC
```

## 476. train-ac9bd498133599c7

Source: mp3_sql/data/train_memory.jsonl line 476

What are the descriptions of the categories that products with product descriptions that contain the letter t are in?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT product_category_description
FROM Products
JOIN product_characteristic_value ON Products.product_id = product_characteristic_value.product_id
JOIN Characteristics ON product_characteristic_value.characteristic_id = Characteristics.characteristic_id
WHERE product_description LIKE '%t%';
```

Reference:
```sql
SELECT T1.product_category_description FROM ref_product_categories AS T1 JOIN products AS T2 ON T1.product_category_code  =  T2.product_category_code WHERE T2.product_description LIKE '%t%'
```

## 477. train-e5982841ef130850

Source: mp3_sql/data/train_memory.jsonl line 477

List the names of buildings with at least 200 feet of height and with at least 20 floors.

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT building.Name
FROM building
WHERE building.Height_feet >= 200 AND building.Floors >= 20;
```

Reference:
```sql
SELECT name FROM building WHERE height_feet  >=  200 AND floors  >=  20
```

## 478. train-ecc17dd83734f218

Source: mp3_sql/data/train_memory.jsonl line 478

How many distinct locations of perpetrators are there?

Structural comparison: Inspect tables, columns, projections, predicates and equivalent SQL forms.

Draft:
```sql
SELECT COUNT(DISTINCT Location) AS DistinctLocations
FROM perpetrator;
```

Reference:
```sql
SELECT count(DISTINCT LOCATION) FROM perpetrator
```

## 479. train-fe5f1350463bb4e6

Source: mp3_sql/data/train_memory.jsonl line 479

What are the campuses that had between 600 and 1000 faculty members in 2004?

Structural comparison: JOIN: 2 -> 1

Draft:
```sql
SELECT Campuses.Id
FROM Campuses
JOIN csu_fees ON Campuses.Id = csu_fees.Campus
JOIN faculty ON Campuses.Id = faculty.Campus
WHERE Year = 2004 AND Faculty.Faculty >= 600 AND Faculty.Faculty <= 1000;
```

Reference:
```sql
SELECT T1.campus FROM campuses AS t1 JOIN faculty AS t2 ON t1.id  =  t2.campus WHERE t2.faculty  >=  600 AND t2.faculty  <=  1000 AND T1.year  =  2004
```

## 480. train-1d94f9a8b43cd5b7

Source: mp3_sql/data/train_memory.jsonl line 480

What distinct accelerator names are compatible with the browswers that have market share higher than 15?

Structural comparison: DISTINCT: 0 -> 1

Draft:
```sql
SELECT accelerator.name
FROM Web_client_accelerator
JOIN accelerator_compatible_browser ON Web_client_accelerator.id = accelerator_compatible_browser.accelerator_id
JOIN browser ON accelerator_compatible_browser.browser_id = browser.id
WHERE browser.market_share > 15;
```

Reference:
```sql
SELECT DISTINCT T1.name FROM web_client_accelerator AS T1 JOIN accelerator_compatible_browser AS T2 ON T2.accelerator_id  =  T1.id JOIN browser AS T3 ON T2.browser_id  =  T3.id WHERE T3.market_share  >  15;
```
