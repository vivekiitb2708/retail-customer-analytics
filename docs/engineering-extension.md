# Add as-of customer RFM features without future-event leakage

RFM feature extraction uses an explicit observation window and excludes future events and cancelled orders. Refund events reduce net monetary value without counting as purchases. The original dashboard remains unchanged; segment thresholds and profitability are not supplied. Personal exercise: choose defensible segmentation thresholds and explain refund timing and customer-window bias.

This is an AI-assisted draft implementation; validation and personal exercise are pending. Run the existing unittest discovery command. No new empirical results are claimed.
