# Vehicle commands (64)

All are `POST https://owner-api.teslamotors.com/api/1/vehicles/{vin}/command/<action>` with the bearer token. The vehicle must be online (see `POST api/1/vehicles/{vin}/wake_up`). Some commands require the response to be followed by polling `vehicle_data` for state change.

| Action | Description | Endpoint key |
|---|---|---|
| `actuate_trunk` | Open/close the front or rear trunk (`which_trunk=front|rear`). | ACTUATE_TRUNK |
| `add_managed_charging_site` | Add a managed charging site (location-based charging schedule). | ADD_MANAGED_CHARGING_SITE |
| `adjust_volume` | Set or adjust the media volume (`volume`). | ADJUST_VOLUME |
| `auto_conditioning_start` | Turn climate control on (HVAC). | CLIMATE_ON |
| `auto_conditioning_stop` | Turn climate control off. | CLIMATE_OFF |
| `cancel_software_update` | Cancel a downloaded, pending software update install. | CANCEL_SOFTWARE_UPDATE |
| `charge_port_door_close` | Close the charge port door. | CHARGE_PORT_DOOR_CLOSE |
| `charge_port_door_open` | Open the charge port door. | CHARGE_PORT_DOOR_OPEN |
| `charge_start` | Start charging. | START_CHARGE |
| `charge_stop` | Stop charging. | STOP_CHARGE |
| `dashcam_save_clip` | Save a dashcam clip. | DASHCAM_SAVE_CLIP |
| `door_lock` | Lock the vehicle doors. | LOCK |
| `door_unlock` | Unlock the vehicle doors. | UNLOCK |
| `flash_lights` | Flash the headlights. | FLASH_LIGHTS |
| `get_active_route` | Read the active navigation route. | NAVIGATION_ROUTE |
| `get_charge_on_solar_feature` | Read the Charge on Solar feature settings. | GET_CHARGE_ON_SOLAR_FEATURE |
| `get_managed_charging_sites` | List managed charging sites. | GET_MANAGED_CHARGING_SITES |
| `honk_horn` | Honk the horn. | HONK_HORN |
| `media_next_fav` | Skip to next favourite media item. | MEDIA_NEXT_FAVORITE |
| `media_next_track` | Skip to next media track. | MEDIA_NEXT_TRACK |
| `media_prev_fav` | Skip to previous favourite media item. | MEDIA_PREVIOUS_FAVORITE |
| `media_prev_track` | Skip to previous media track. | MEDIA_PREVIOUS_TRACK |
| `media_toggle_playback` | Play/pause media. | MEDIA_TOGGLE_PLAYBACK |
| `media_volume_down` | Lower media volume by one step. | MEDIA_VOLUME_DOWN |
| `media_volume_up` | Raise media volume by one step. | MEDIA_VOLUME_UP |
| `navigation_gps_destination_request` | Send a destination request to the vehicle navigation. | SEND_GPS_DESTINATION_TO_VEHICLE |
| `navigation_gps_request` | Send a GPS destination to the vehicle navigation. | SEND_GPS_TO_VEHICLE |
| `navigation_sc_request` | Send a Supercharger destination to the vehicle navigation. | SEND_SC_TO_VEHICLE |
| `navigation_waypoints_request` | Send waypoints to the vehicle navigation. | SEND_WAYPOINTS_TO_VEHICLE |
| `process_vehicle_action` | Run a generic vehicle action. | PROCESS_VEHICLE_ACTION |
| `remote_auto_seat_climate_request` | Set automatic seat climate (heating/cooling) on/off for a seat. | REMOTE_AUTO_SEAT_CLIMATE_REQUEST |
| `remote_auto_steering_wheel_heat_climate_request` | Set automatic steering-wheel heat climate on/off. | REMOTE_AUTO_STEERING_WHEEL_HEAT_CLIMATE_REQUEST |
| `remote_boombox` | Play a sound through the exterior boombox speaker. | REMOTE_BOOMBOX |
| `remote_seat_cooler_request` | Set seat cooler level for a seat. | REMOTE_SEAT_COOLING_REQUEST |
| `remote_seat_heater_request` | Set seat heater level for a seat. | REMOTE_SEAT_HEATER_REQUEST |
| `remote_start_drive` | Enable remote start (needs a password). | REMOTE_START |
| `remote_steering_wheel_heat_level_request` | Set steering-wheel heat level. | REMOTE_STEERING_WHEEL_HEAT_LEVEL_REQUEST |
| `remote_steering_wheel_heater_request` | Turn steering-wheel heater on/off. | REMOTE_STEERING_WHEEL_HEATER_REQUEST |
| `remove_managed_charging_site` | Remove a managed charging site. | REMOVE_MANAGED_CHARGING_SITE |
| `reset_valet_pin` | Reset the valet mode PIN. | RESET_VALET_PIN |
| `schedule_software_update` | Schedule a software update install time. | SCHEDULE_SOFTWARE_UPDATE |
| `set_bioweapon_mode` | Enable/disable HEPA Bioweapon Defense Mode (`on`, `manual_override`). | HVAC_BIOWEAPON_MODE |
| `set_cabin_overheat_protection` | Set Cabin Overheat Protection mode and temperature. | SET_CABIN_OVERHEAT_PROTECTION |
| `set_charge_limit` | Set the charge limit percentage (`percent`). | CHANGE_CHARGE_LIMIT |
| `set_charging_amps` | Set the charging current limit in amps (`charging_amps`). | CHARGING_AMPS |
| `set_climate_keeper_mode` | Set Climate Keeper mode (off, on, dog, camp). | SET_CLIMATE_KEEPER_MODE |
| `set_cop_temp` | Set Cabin Overheat Protection target temperature. | SET_COP_TEMP |
| `set_preconditioning_max` | Start/stop max defrost/preconditioning. | MAX_DEFROST |
| `set_scheduled_charging` | Enable/disable scheduled charging and set the start time. | SCHEDULED_CHARGING |
| `set_scheduled_departure` | Enable/disable scheduled departure and set times/temperature. | SCHEDULED_DEPARTURE |
| `set_sentry_mode` | Enable/disable Sentry Mode (`on`). | SET_SENTRY_MODE |
| `set_temps` | Set cabin temperature setpoints (`driver_temp`, `passenger_temp`). | CHANGE_CLIMATE_TEMPERATURE_SETTING |
| `set_valet_mode` | Enable/disable valet mode (with PIN). | SET_VALET_MODE |
| `share` | Share the vehicle with another user (send-to-vehicle share). | SEND_TO_VEHICLE |
| `speed_limit_activate` | Enable speed limit mode (with PIN). | SPEED_LIMIT_ACTIVATE |
| `speed_limit_clear_pin` | Clear the speed limit PIN. | SPEED_LIMIT_CLEAR_PIN |
| `speed_limit_deactivate` | Disable speed limit mode (with PIN). | SPEED_LIMIT_DEACTIVATE |
| `speed_limit_set_limit` | Set the speed limit value (`speed_limit`). | SPEED_LIMIT_SET_LIMIT |
| `sun_roof_control` | Control the sunroof (`state=open|close|vent`). | CHANGE_SUNROOF_STATE |
| `take_drivenote` | Create/update a Drive Note on the vehicle. | TAKE_DRIVENOTE |
| `trigger_homelink` | Trigger a HomeLink garage/gate opener. | TRIGGER_HOMELINK |
| `upcoming_calendar_entries` | Sync calendar entries to the vehicle. | CALENDAR_SYNC |
| `update_charge_on_solar_feature` | Update Charge on Solar feature settings. | UPDATE_CHARGE_ON_SOLAR_FEATURE |
| `window_control` | Open/close/vent a window (`command`, `lat`, `lon`). | WINDOW_CONTROL |

Related non-command vehicle endpoints: `POST api/1/vehicles/{vin}/wake_up`, `POST api/1/vehicles/{vin}/signed_command`, `GET api/1/vehicles/{vin}/command_summary` (see endpoints.md).