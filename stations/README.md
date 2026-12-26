# Inspect the Mitsubishi station

Open a **copy** of [rv8crl.rdk](rv8crl.rdk) in RoboDK in an offline environment. The archived file contains a Mitsubishi RV-8CRL base and numbered targets 1 through 96. Keep the original save untouched. Saving from another version can change the binary layout.

1. Keep the robot disconnected. Inspect the station tree and open the joint values for Target 1. You should see about 43.45°, −2.43°, 23.87°, 0°, 0.20° and 0°.
2. Compare J2 at Targets 44, 45 and 46 with the [target table](../results/targets.csv). The middle value is 11.20°, between 108.93° and 109.79°.
3. Inspect J5 at Targets 34 and 61. The [difference table](../results/differences.csv) records all three exceptions.
4. To reproduce the comparison without RoboDK, run the Python analysis at the repository root. The reader checks the original file digest before interpreting any target records.

The [other stations](examples/) represent separate design experiments. No station in this archive is cleared for physical execution. The measured tool, reference frames, payload, joint limits, trajectory timing, collision clearances and controller configuration would need independent validation.
