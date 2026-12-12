# D1 Early Stop on `valid` (Close H7)

- **Reason:** no W in {15, 21, 31} beat both TF-IDF and window length controls on valid -> close H7
- **Test split was NOT evaluated.**

{
 "15": {
  "model_net_med": 16.1922,
  "tfidf_net_med": 17.4377,
  "length_nets": {
   "chars_shorter": 2.669,
   "tokens_shorter": -0.5338,
   "length_only": 3.5587
  },
  "max_length_net_med": 3.5587,
  "beats_tfidf": false,
  "beats_all_length": true,
  "eligible": false
 },
 "21": {
  "model_net_med": 15.6584,
  "tfidf_net_med": 16.0142,
  "length_nets": {
   "chars_shorter": 3.5587,
   "tokens_shorter": 1.4235,
   "length_only": 3.5587
  },
  "max_length_net_med": 3.5587,
  "beats_tfidf": false,
  "beats_all_length": true,
  "eligible": false
 },
 "31": {
  "model_net_med": 13.879,
  "tfidf_net_med": 15.6584,
  "length_nets": {
   "chars_shorter": 4.8043,
   "tokens_shorter": 3.0249,
   "length_only": 3.9146
  },
  "max_length_net_med": 4.8043,
  "beats_tfidf": false,
  "beats_all_length": true,
  "eligible": false
 }
}
