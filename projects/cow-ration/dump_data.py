import json, data
def dump():
    return {k: getattr(data, k) for k in ["INRA_FORMAT","INRA_MILK","INRA_BCS","INRA_LACT","INRA_GEST","INRA_MAT","ICAR_MAINT","ICAR_PREG","ICAR_MILK","A6_MAINT","A6_GEST","A6_MILK","A6_BW_LOSS","A6_BW_GAIN","HEART_GIRTH","MINERALS","DEFAULTS","CLASS_KG","SCENARIOS"]} | {"FEEDS": data.feeds()}
if __name__ == "__main__":
    print(json.dumps(dump()))
