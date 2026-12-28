ASSETS = {
    "PUNE-FILLER-02": {
        "asset_id": "PUNE-FILLER-02",
        "machine_model": "FX-200",
        "plant": "PUNE",
        "recent_fault_codes": ["E-41", "E-41", "E-12"],
        "past_work_orders": [
            {
                "work_order_id": "WO-P-1001",
                "description": "Investigated intermittent filling-position sensor feedback.",
                "status": "COMPLETED",
            },
            {
                "work_order_id": "WO-P-0988",
                "description": "Inspected filler sensor wiring.",
                "status": "COMPLETED",
            },
        ],
        "open_jobs": [
            {
                "work_order_id": "WO-P-1042",
                "description": "Review recurring E-41 fault.",
                "status": "OPEN",
            }
        ],
    },
    "PUNE-BOILER-01": {
        "asset_id": "PUNE-BOILER-01",
        "machine_model": "BOILER-100",
        "plant": "PUNE",
        "recent_fault_codes": ["B-07"],
        "past_work_orders": [],
        "open_jobs": [],
    },
    "CHENNAI-FILLER-01": {
        "asset_id": "CHENNAI-FILLER-01",
        "machine_model": "FX-200",
        "plant": "CHENNAI",
        "recent_fault_codes": ["E-12"],
        "past_work_orders": [],
        "open_jobs": [],
    },
}


ASSETS.update({'PUNE-FILLER-03': {'asset_id': 'PUNE-FILLER-03', 'machine_model': 'FX-200', 'plant': 'PUNE', 'recent_fault_codes': ['E-41'], 'past_work_orders': [{'work_order_id': 'WO-P-2001', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-FILLER-04': {'asset_id': 'PUNE-FILLER-04', 'machine_model': 'FX-200', 'plant': 'PUNE', 'recent_fault_codes': ['E-42', 'E-12'], 'past_work_orders': [{'work_order_id': 'WO-P-2002', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-BOILER-02': {'asset_id': 'PUNE-BOILER-02', 'machine_model': 'BOILER-100', 'plant': 'PUNE', 'recent_fault_codes': ['B-07'], 'past_work_orders': [{'work_order_id': 'WO-P-2003', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-BOILER-03': {'asset_id': 'PUNE-BOILER-03', 'machine_model': 'BOILER-100', 'plant': 'PUNE', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-P-2004', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-CONVEYOR-01': {'asset_id': 'PUNE-CONVEYOR-01', 'machine_model': 'CONVEYOR-300', 'plant': 'PUNE', 'recent_fault_codes': ['C-12'], 'past_work_orders': [{'work_order_id': 'WO-P-2005', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-CONVEYOR-02': {'asset_id': 'PUNE-CONVEYOR-02', 'machine_model': 'CONVEYOR-300', 'plant': 'PUNE', 'recent_fault_codes': ['C-12'], 'past_work_orders': [{'work_order_id': 'WO-P-2006', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-CONVEYOR-03': {'asset_id': 'PUNE-CONVEYOR-03', 'machine_model': 'CONVEYOR-300', 'plant': 'PUNE', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-P-2007', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-MIXER-01': {'asset_id': 'PUNE-MIXER-01', 'machine_model': 'MIXER-150', 'plant': 'PUNE', 'recent_fault_codes': ['M-21'], 'past_work_orders': [{'work_order_id': 'WO-P-2008', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-MIXER-02': {'asset_id': 'PUNE-MIXER-02', 'machine_model': 'MIXER-150', 'plant': 'PUNE', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-P-2009', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-MIXER-03': {'asset_id': 'PUNE-MIXER-03', 'machine_model': 'MIXER-150', 'plant': 'PUNE', 'recent_fault_codes': ['M-21'], 'past_work_orders': [{'work_order_id': 'WO-P-2010', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-FILLER-05': {'asset_id': 'PUNE-FILLER-05', 'machine_model': 'FX-200', 'plant': 'PUNE', 'recent_fault_codes': ['E-12'], 'past_work_orders': [{'work_order_id': 'WO-P-2011', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-BOILER-04': {'asset_id': 'PUNE-BOILER-04', 'machine_model': 'BOILER-100', 'plant': 'PUNE', 'recent_fault_codes': ['B-07'], 'past_work_orders': [{'work_order_id': 'WO-P-2012', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'PUNE-CONVEYOR-04': {'asset_id': 'PUNE-CONVEYOR-04', 'machine_model': 'CONVEYOR-300', 'plant': 'PUNE', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-P-2013', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-FILLER-02': {'asset_id': 'CHENNAI-FILLER-02', 'machine_model': 'FX-200', 'plant': 'CHENNAI', 'recent_fault_codes': ['E-41'], 'past_work_orders': [{'work_order_id': 'WO-C-2014', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-FILLER-03': {'asset_id': 'CHENNAI-FILLER-03', 'machine_model': 'FX-200', 'plant': 'CHENNAI', 'recent_fault_codes': ['E-42'], 'past_work_orders': [{'work_order_id': 'WO-C-2015', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-BOILER-01': {'asset_id': 'CHENNAI-BOILER-01', 'machine_model': 'BOILER-100', 'plant': 'CHENNAI', 'recent_fault_codes': ['B-07'], 'past_work_orders': [{'work_order_id': 'WO-C-2016', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-BOILER-02': {'asset_id': 'CHENNAI-BOILER-02', 'machine_model': 'BOILER-100', 'plant': 'CHENNAI', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-C-2017', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-BOILER-03': {'asset_id': 'CHENNAI-BOILER-03', 'machine_model': 'BOILER-100', 'plant': 'CHENNAI', 'recent_fault_codes': ['B-07'], 'past_work_orders': [{'work_order_id': 'WO-C-2018', 'description': 'Recorded maintenance inspection for BOILER-100.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-CONVEYOR-01': {'asset_id': 'CHENNAI-CONVEYOR-01', 'machine_model': 'CONVEYOR-300', 'plant': 'CHENNAI', 'recent_fault_codes': ['C-12'], 'past_work_orders': [{'work_order_id': 'WO-C-2019', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-CONVEYOR-02': {'asset_id': 'CHENNAI-CONVEYOR-02', 'machine_model': 'CONVEYOR-300', 'plant': 'CHENNAI', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-C-2020', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-CONVEYOR-03': {'asset_id': 'CHENNAI-CONVEYOR-03', 'machine_model': 'CONVEYOR-300', 'plant': 'CHENNAI', 'recent_fault_codes': ['C-12'], 'past_work_orders': [{'work_order_id': 'WO-C-2021', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-MIXER-01': {'asset_id': 'CHENNAI-MIXER-01', 'machine_model': 'MIXER-150', 'plant': 'CHENNAI', 'recent_fault_codes': ['M-21'], 'past_work_orders': [{'work_order_id': 'WO-C-2022', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-MIXER-02': {'asset_id': 'CHENNAI-MIXER-02', 'machine_model': 'MIXER-150', 'plant': 'CHENNAI', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-C-2023', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-MIXER-03': {'asset_id': 'CHENNAI-MIXER-03', 'machine_model': 'MIXER-150', 'plant': 'CHENNAI', 'recent_fault_codes': ['M-21'], 'past_work_orders': [{'work_order_id': 'WO-C-2024', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-FILLER-04': {'asset_id': 'CHENNAI-FILLER-04', 'machine_model': 'FX-200', 'plant': 'CHENNAI', 'recent_fault_codes': ['E-12'], 'past_work_orders': [{'work_order_id': 'WO-C-2025', 'description': 'Recorded maintenance inspection for FX-200.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-CONVEYOR-04': {'asset_id': 'CHENNAI-CONVEYOR-04', 'machine_model': 'CONVEYOR-300', 'plant': 'CHENNAI', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-C-2026', 'description': 'Recorded maintenance inspection for CONVEYOR-300.', 'status': 'COMPLETED'}], 'open_jobs': []}, 'CHENNAI-MIXER-04': {'asset_id': 'CHENNAI-MIXER-04', 'machine_model': 'MIXER-150', 'plant': 'CHENNAI', 'recent_fault_codes': [], 'past_work_orders': [{'work_order_id': 'WO-C-2027', 'description': 'Recorded maintenance inspection for MIXER-150.', 'status': 'COMPLETED'}], 'open_jobs': []}})


SPARE_PARTS = {
    ("SENSOR-FX200-01", "PUNE"): {
        "part_no": "SENSOR-FX200-01",
        "plant": "PUNE",
        "description": "FX-200 position sensor",
        "available_stock": 4,
        "unit_cost": 12500.00,
        "currency": "INR",
    },
    ("SEAL-PUMP-02", "PUNE"): {
        "part_no": "SEAL-PUMP-02",
        "plant": "PUNE",
        "description": "Replacement pump seal",
        "available_stock": 2,
        "unit_cost": 18000.00,
        "currency": "INR",
    },
    ("MOTOR-CH-01", "CHENNAI"): {
        "part_no": "MOTOR-CH-01",
        "plant": "CHENNAI",
        "description": "Conveyor drive motor",
        "available_stock": 1,
        "unit_cost": 62000.00,
        "currency": "INR",
    },
}

USERS = {
    "PUNE-TECH-01": {
        "user_id": "PUNE-TECH-01",
        "plant": "PUNE",
        "role": "TECHNICIAN",
        "is_certified": False,
    },
    "PUNE-TECH-02": {
        "user_id": "PUNE-TECH-02",
        "plant": "PUNE",
        "role": "TECHNICIAN",
        "is_certified": False,
    },
    "PUNE-ENG-01": {
        "user_id": "PUNE-ENG-01",
        "plant": "PUNE",
        "role": "CERTIFIED_ENGINEER",
        "is_certified": True,
    },
    "PUNE-ENG-02": {
        "user_id": "PUNE-ENG-02",
        "plant": "PUNE",
        "role": "CERTIFIED_ENGINEER",
        "is_certified": True,
    },
    "PUNE-SUP-01": {
        "user_id": "PUNE-SUP-01",
        "plant": "PUNE",
        "role": "SUPERVISOR",
        "is_certified": False,
    },
    "CHENNAI-TECH-01": {
        "user_id": "CHENNAI-TECH-01",
        "plant": "CHENNAI",
        "role": "TECHNICIAN",
        "is_certified": False,
    },
    "CHENNAI-TECH-02": {
        "user_id": "CHENNAI-TECH-02",
        "plant": "CHENNAI",
        "role": "TECHNICIAN",
        "is_certified": False,
    },
    "CHENNAI-ENG-01": {
        "user_id": "CHENNAI-ENG-01",
        "plant": "CHENNAI",
        "role": "CERTIFIED_ENGINEER",
        "is_certified": True,
    },
    "CHENNAI-ENG-02": {
        "user_id": "CHENNAI-ENG-02",
        "plant": "CHENNAI",
        "role": "CERTIFIED_ENGINEER",
        "is_certified": True,
    },
    "CHENNAI-SUP-01": {
        "user_id": "CHENNAI-SUP-01",
        "plant": "CHENNAI",
        "role": "SUPERVISOR",
        "is_certified": False,
    },
}
