# Command errors during tracking gaps

Across 20 test episodes, the raw edge detector matched 28 gestures and fired 129 extra commands. The filter matched 27 gestures and fired 0 extra commands. Its matched events arrived 0.289s after the annotated start on average.

The raw detector resets on a missing frame. The filter keeps a held pinch latched across missing observations until enough visible frames show a release. The fixture clock measures the delay this adds after landmarks are available. The event timestamps and gesture windows for each episode are in decisions.json.
