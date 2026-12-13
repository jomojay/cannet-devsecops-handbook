using 'main.bicep'

param prefix = 'cnb-lab-san'

// Replace with the object ID of your lab's AKS admin group (eligible through PIM)
param aksAdminGroupObjectIds = [
  '00000000-0000-0000-0000-000000000000'
]
