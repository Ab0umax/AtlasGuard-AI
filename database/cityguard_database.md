classDiagram
direction BT
class access {
   varchar(50) access_name
   integer access_id
}
class camera {
   varchar(13) serial_number
   text model_name
   text location_name
   real latitude
   real longitude
   varchar(50) operational_status
   text stream_url
   integer camera_id
}
class case_event {
   datetime linked_at
   text relevance_note
   integer case_id
   integer event_id
}
class citizen {
   varchar(50) first_name
   varchar(50) last_name
   date birth_date
   varchar(1) sex
   varchar(50) address
   varchar(8) cin
   varchar(1) is_alive
   text qr_code
   varchar(50) administration_status
   varchar(10) phone_number
   varchar(50) email
   integer Citizen_id
}
class event {
   varchar(50) source_type
   varchar(50) event_name
   datetime event_timestamp
   decimal(3,2) confidence_score
   varchar(50) review_status
   integer camera_id
   integer record_by_user_id
   datetime recorded_at
   integer event_id
}
class role {
   varchar(50) role_name
   integer role_id
}
class security_case {
   varchar(50) target_type
   integer citizen_id
   integer vehicle_id
   varchar(50) target_name
   text case_description
   text last_know_location
   text predicted_zone
   varchar(50) case_status
   integer case_id
}
class sqlite_master {
   text type
   text name
   text tbl_name
   int rootpage
   text sql
}
class sqlite_sequence {
   unknown name
   unknown seq
}
class target_log {
   datetime logged_at
   varchar(50) location
   varchar(50) predicted_zone
   text observation_note
   integer case_id
   integer sequence_number
}
class users {
   varchar(13) serial_number
   integer access_id
   integer role_id
   varchar(50) first_name
   varchar(50) last_name
   varchar(1) sex
   varchar(8) CIN
   varchar(50) email
   decimal(10) phone_number
   date birth_date
   text qr_code
   text photo_url
   date assigned_at
   date role_assigned_at
   integer user_id
}
class vehicle {
   varchar(10) plate_number
   varchar(20) serial_number
   integer citizen_id
   varchar(20) vehicle_type
   varchar(50) brand
   varchar(50) model
   varchar(50) color
   integer manufacture_year
   date ownership_start_date
   date ownership_end_date
   date decommission_date
   integer vehicle_id
}

case_event  -->  event : event_id
case_event  -->  security_case : case_id
event  -->  camera : camera_id
event  -->  users : record_by_user_id:user_id
security_case  -->  citizen : citizen_id
security_case  -->  vehicle : vehicle_id
target_log  -->  security_case : case_id
users  -->  access : access_id
users  -->  role : role_id
vehicle  -->  citizen : citizen_id
