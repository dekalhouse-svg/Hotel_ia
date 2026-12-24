export type Room = {
  id: number
  name: string
  description: string
  capacity: number
  price_per_night: number
  total_units: number
}

export type Hotel = {
  id: number
  name: string
  slug: string
  city: string
  address: string
  description: string
  image_url: string
  price_from: number
  rating: string
  latitude: number
  longitude: number
  amenities: string[]
  rooms: Room[]
}
