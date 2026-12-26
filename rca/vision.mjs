// A single scoped DSH native tool. The gateway only executes the pending action once.
export const name = 'rca-viewport'
export const inject = ['tools']
export function apply(ctx) {
  ctx.tools.register({
    name: 'rca_screen',
    description: 'Execute the selected screenshot-based pointer or keyboard input and refresh the viewport.',
    parameters: {type: 'object', properties: {turn: {type:'integer'}}, required:['turn'], additionalProperties:false},
    output: {schema:{type:"string"},render:(_args,value)=>[{type:"text",text:value}]},
    async execute(args) {
      const res = await fetch(process.env.RCA_ENDPOINT + '/step', {
        method:'POST', headers:{'Content-Type':'application/json','Authorization':'Bearer '+process.env.RCA_SESSION},
        body:JSON.stringify({turn: args.turn}), signal:AbortSignal.timeout(30000)
      })
      if (!res.ok) throw new Error('RCA input rejected: '+res.status)
      return await res.text()
    }
  })
}
