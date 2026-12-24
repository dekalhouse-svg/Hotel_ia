import { useEffect } from 'react'
import { useMap } from 'react-leaflet'
import type { Hotel } from '../types/hotel'

export default function MapFitBounds({ hotels }: { hotels: Hotel[] }) {
  const map = useMap()

  useEffect(() => {
    const locations = hotels.filter((hotel) => hotel.latitude != null && hotel.longitude != null && Number.isFinite(Number(hotel.latitude)) && Number.isFinite(Number(hotel.longitude)))
    if (locations.length === 0) return
    map.fitBounds(
      locations.map((hotel) => [Number(hotel.latitude), Number(hotel.longitude)] as [number, number]),
      { padding: [24, 24], maxZoom: 5 },
    )
  }, [hotels, map])

  return null
}
