// PP-05 step 1: a monthly budget on the lab resource group, with alerts at 50%, 80% and 100%.
// Deploy BEFORE anything else:
//   az deployment group create -g <rg> -f tools/budget.bicep -p amount=20 contactEmail=you@example.com
targetScope = 'resourceGroup'

@description('Monthly budget in your billing currency')
param amount int = 20

@description('Who receives the alerts')
param contactEmail string

@description('First day of the current month, yyyy-MM-01 (budgets must start on the first of a month)')
param startDate string = '${utcNow('yyyy-MM')}-01'

resource budget 'Microsoft.Consumption/budgets@2023-11-01' = {
  name: 'pp05-lab-budget'
  properties: {
    category: 'Cost'
    amount: amount
    timeGrain: 'Monthly'
    timePeriod: {
      startDate: startDate
    }
    notifications: {
      actual50: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 50
        thresholdType: 'Actual'
        contactEmails: [ contactEmail ]
      }
      actual80: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 80
        thresholdType: 'Actual'
        contactEmails: [ contactEmail ]
      }
      forecast100: {
        enabled: true
        operator: 'GreaterThanOrEqualTo'
        threshold: 100
        thresholdType: 'Forecasted'
        contactEmails: [ contactEmail ]
      }
    }
  }
}
