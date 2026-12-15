#!/bin/sh
# Lazzzypaws takes texts only: after kit/build.py, turn call links into text links.
sed -i 's#tel:0435303377#sms:0435303377#g; s#Call 0435 303 377#Text 0435 303 377#g' "$(dirname "$0")/index.html"
