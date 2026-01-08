import axios from "axios"

const api = axios.create({
  baseURL: "/api"
})

export const getPatentes = () =>
  api.get("/patentes").then(r => r.data)

export const getTemperaturas = (userId, fromDate, toDate) =>
  api.get("/temperaturas", {
    params: {
      user_id: userId,
      from_date: fromDate,
      to_date: toDate
    }
  }).then(r => r.data)

export const generarInformeTemperaturas = (payload) =>
  api.post("/reports/temperatures", payload, {
    responseType: "blob"
  })
