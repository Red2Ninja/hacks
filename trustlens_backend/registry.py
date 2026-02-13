registry_db = {}

def store_registry(fingerprint, result):

    registry_db[fingerprint] = {
        **result,

        "votes": {
            "misleading": 0,
            "authentic": 0
        }
    }


def get_registry_record(fingerprint):
    return registry_db.get(fingerprint)


# ✅ SAFE AUTO-CREATE
def ensure_registry_record(fingerprint, ai_score):

    if fingerprint not in registry_db:

        store_registry(fingerprint, {
            "trust_score": ai_score,
            "trust_level": "UNVERIFIED 🟡"
        })

    return registry_db[fingerprint]
