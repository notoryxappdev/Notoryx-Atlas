# Confidence-weighted coverage

confidence_weighted_coverage(observations) computes the fraction of measured
reception confidence that corresponds to successful reception. Each measured
observation contributes its confidence to the denominator; successful measured
observations also contribute to the numerator.

Inferred and predicted observations are excluded. A result of 0.0 is returned
when there are no measured observations or their total confidence is zero.

This metric complements the ordinary measured-observation ratio. It is only as
reliable as the supplied confidence values and does not predict RF propagation,
account for correlated samples, or establish geographic coverage.
