Music Festival Management System

Project overview 
A Python command-line program for running a music festival. Organisers manage performers, stages, food vendors, tickets and schedules Visitors view shows, book and cancel seats, and browse food stalls. Data is saved in JSON files, so it is kept between runs.

File                             Purpose

main.py                          Holds the main menus and dashboard
src/Performer Management.py      Add, view, update and delete performers
src/Stage Management.py          Add, display, update and delete stages
src/Vendor Management.py         Add, view, update and delete food vendors
src/Ticket Management.py         Manage ticket types, prices, quantities and sales
src/Integration.py               Schedule performances and allocate vendor pitches
src/Seat Booking.py              Seat plans, booking and cancellations

Requirements 
- python 3.12 or newer
- No third-party packages

Folder Layout
project/
├── data/          (created when data is first saved)
├── pytest/
├── src/
│   ├── __pycache__/
│   ├── Integration.py
│   ├── Performer Management.py
│   ├── Seat Booking.py
│   ├── Stage Management.py
│   ├── Ticket Management.py
│   └── Vendor Management.py
├── .gitignore
└── main.py

How to run
Open a terminal in the project folder and run 'python main.py'

Using the program

Fist time setup
Visitor can only book once there is something to book. Under 'Register and manage':

1. Add performers. Three sample performers are created automatically on first use.
2. Add at least one stage.
3. Add at least one ticket type.
4. Schedule a performance, using a performer ID and a stage ID.
5. Optionally, add food vendors and allocate pitches.

Visitor menu
View performances.
Book a ticket: choose a show, ticket type and seat, then enter a name and email. Type cancel to stop.
Cancel a booking: choose the show and seat.
Browse food vendors.

Register and manage menu
Manage performers, stages, vendors and tickets.
Schedule performances and allocate vendor pitches. One stage or performer cannot have overlapping shows, and one pitch cannot be allocated twice on the same date.
View the dashboard of festival totals.

Data files
The 'data' folder holds performer.json, stage.json, vendor.json, ticket.json, schedule.json, allocation.json and booking.json.

Known limitations
Updating, deleting and selling tickets from the menu reports "Ticket not found", even for a valid ID.
A stage's assigned performer is separate from the performance schedule.
Deleting a performer, stage or vendor does not remove its schedule entries or pitch allocations.