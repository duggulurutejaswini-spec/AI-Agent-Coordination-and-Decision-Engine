from database.models import (
    create_tables,
    insert_sample_doctors,
    insert_sample_slots
)

create_tables()
print("Database created successfully!")

insert_sample_doctors()
print("Doctors inserted!")

insert_sample_slots()
print("Time slots inserted!")