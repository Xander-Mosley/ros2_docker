#!/usr/bin/env bash
set -euo pipefail
cd ../ 
modules=(
  uas_mavros_state_adaptor
  uas_core
  uas_command_arbiter
  uas_safety_supervisor
  uas_pymavlink_command_gateway
  uas_mission_packages
  uas_planner
  uas_guidance
  uas_bringup
)

for module in "${modules[@]}"; do
  url="$(git -C "$module" remote get-url origin 2>/dev/null)"

  if [ -z "$url" ]; then
    echo "Skipping $module: no origin remote configured"
    continue
  fi

  echo "Adding $module -> $url"
  git submodule add --force "$url" "$module"
done

git add .gitmodules
git add "${modules[@]}"

echo
echo "Done. Review with:"
echo "  git status"
echo "  git submodule status"