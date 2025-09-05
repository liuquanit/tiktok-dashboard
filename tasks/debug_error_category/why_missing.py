from tasks.debug_error_category.debug_error_catch import DebugErrorCatch

client = DebugErrorCatch()

mapping_list = client.get_id_mapping()

for s in mapping_list:
    s