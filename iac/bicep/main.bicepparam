using 'main.bicep'

param prefix = 'cnb-lab-weu'

// Replace with the object ID of your lab's AKS admin group (eligible through PIM)
param aksAdminGroupObjectIds = [
  '00000000-0000-0000-0000-000000000000'
]

// Lab only: uncomment to cut cost for a short-lived deployment (portfolio project PP-05)
// param firewallTier = 'Standard'
