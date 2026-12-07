# Source audit: coco

- File: `instances_val2017.json`
- Images: 5000; annotations with boxes: 36781; images with no boxes: 48
- Mapping status in class_map.yaml: **verified** (taxonomy 1.0)
- Most common declared image sizes: 640x480 (1061), 640x427 (606), 480x640 (336)
- Categories in file: 80

| Source label | Annotations | Images | Crowd | Current treatment |
|---|---:|---:|---:|---|
| person | 11004 | 2693 | 227 | -> person |
| car | 1932 | 535 | 14 | -> car |
| chair | 1791 | 580 | 20 | excluded |
| book | 1161 | 230 | 32 | excluded |
| bottle | 1025 | 379 | 12 | excluded |
| cup | 899 | 390 | 4 | excluded |
| dining table | 697 | 501 | 2 | excluded |
| traffic light | 637 | 191 | 3 | excluded |
| bowl | 626 | 314 | 3 | excluded |
| handbag | 540 | 292 | 0 | excluded |
| bird | 440 | 125 | 13 | excluded |
| boat | 430 | 121 | 6 | excluded |
| truck | 415 | 250 | 1 | -> truck |
| umbrella | 413 | 174 | 6 | excluded |
| bench | 413 | 235 | 2 | excluded |
| cow | 380 | 87 | 8 | excluded |
| banana | 379 | 103 | 9 | excluded |
| carrot | 371 | 81 | 6 | excluded |
| motorcycle | 371 | 159 | 4 | -> motorcycle |
| backpack | 371 | 228 | 0 | excluded |
| sheep | 361 | 65 | 7 | excluded |
| potted plant | 343 | 172 | 1 | excluded |
| wine glass | 343 | 110 | 2 | excluded |
| donut | 338 | 62 | 10 | excluded |
| kite | 336 | 91 | 9 | excluded |
| knife | 326 | 181 | 1 | excluded |
| broccoli | 316 | 71 | 4 | excluded |
| bicycle | 316 | 149 | 2 | -> bicycle |
| cake | 316 | 124 | 6 | excluded |
| suitcase | 303 | 105 | 4 | excluded |
| tv | 288 | 207 | 0 | excluded |
| orange | 287 | 85 | 2 | excluded |
| bus | 285 | 189 | 2 | -> bus |
| pizza | 285 | 153 | 1 | excluded |
| remote | 283 | 145 | 0 | excluded |
| vase | 277 | 137 | 3 | excluded |
| horse | 273 | 128 | 1 | excluded |
| surfboard | 269 | 149 | 2 | excluded |
| zebra | 268 | 85 | 2 | excluded |
| clock | 267 | 204 | 0 | excluded |
| sports ball | 263 | 169 | 3 | excluded |
| cell phone | 262 | 214 | 0 | excluded |
| couch | 261 | 195 | 0 | excluded |
| elephant | 255 | 89 | 3 | excluded |
| tie | 254 | 145 | 2 | excluded |
| spoon | 253 | 153 | 0 | excluded |
| skis | 241 | 120 | 0 | excluded |
| apple | 239 | 76 | 3 | excluded |
| giraffe | 232 | 101 | 0 | excluded |
| laptop | 231 | 183 | 0 | excluded |
| sink | 225 | 187 | 0 | excluded |
| tennis racket | 225 | 167 | 0 | excluded |
| dog | 218 | 177 | 0 | excluded |
| fork | 215 | 155 | 0 | excluded |
| cat | 202 | 184 | 0 | excluded |
| teddy bear | 191 | 94 | 1 | excluded |
| train | 190 | 157 | 0 | excluded |
| skateboard | 179 | 127 | 0 | excluded |
| toilet | 179 | 149 | 0 | excluded |
| sandwich | 177 | 98 | 0 | excluded |
| bed | 163 | 149 | 0 | excluded |
| keyboard | 153 | 106 | 0 | excluded |
| baseball glove | 148 | 100 | 0 | excluded |
| baseball bat | 146 | 97 | 1 | excluded |
| oven | 143 | 115 | 0 | excluded |
| airplane | 143 | 97 | 0 | excluded |
| hot dog | 127 | 51 | 2 | excluded |
| refrigerator | 126 | 101 | 0 | excluded |
| frisbee | 115 | 84 | 0 | excluded |
| mouse | 106 | 88 | 0 | excluded |
| fire hydrant | 101 | 86 | 0 | excluded |
| stop sign | 75 | 69 | 0 | excluded |
| bear | 71 | 49 | 0 | excluded |
| snowboard | 69 | 49 | 0 | excluded |
| parking meter | 60 | 37 | 0 | excluded |
| toothbrush | 57 | 34 | 0 | excluded |
| microwave | 55 | 54 | 0 | excluded |
| scissors | 36 | 28 | 0 | excluded |
| hair drier | 11 | 9 | 0 | excluded |
| toaster | 9 | 8 | 0 | excluded |

Every mapped source label occurs in this file.
