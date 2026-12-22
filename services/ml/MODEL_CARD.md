# Model card: tyre-pressure trend baseline

- **Type:** deterministic ideal-gas correction and descriptive interval; not a trained ML model.
- **Intended use:** demo-only illustration of temperature-normalized pressure and uncertainty output.
- **Inputs:** gauge pressure, temperature, profile-supplied warning threshold, and sensor error.
- **Decision role:** advisory only. It does not evaluate ride readiness or actuate a vehicle.
- **Data:** no external or rider data; unit tests use synthetic values.
- **Threshold provenance:** caller must supply a threshold sourced from the vehicle's OEM profile. No threshold is embedded.
- **Uncertainty:** interval includes observed sample spread and caller-provided sensor error; confidence is a sample-count heuristic and is not calibrated.
- **Known limitations:** ideal-gas approximation, no tire-specific sensor characterization, no validated accuracy, no field data.
- **Deployment:** must remain disabled for production decisions until calibrated against a reference gauge and validated for the vehicle/tire/sensor combination.
