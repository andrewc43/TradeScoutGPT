#!/bin/bash

# Activate virtualenv
source /root/AutoGPT/autogpt-env/bin/activate

# Go to project dir
cd /root/AutoGPT || exit 1

# Timestamp
echo "==== Komodo run: $(date) ====" >> cron.log

# Run Komodo with auto task
python3 -m autogpt \
  --ai-name "Komodo" \
  --ai-role "Autonomous research and improvement agent" \ 
  --task "Review recent activity, learn new relevant info, improve internal memory, and propose next actions." \
  >> cron.log 2>&1

echo "==== Finished ====" >> cron.log
