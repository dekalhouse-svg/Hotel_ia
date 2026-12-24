import { ArrowRight, Heart, MapPin, Star } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import type { Hotel } from '../types/hotel'

type HotelCardProps = {
  hotel: Hotel
  favorite: boolean
  formatMoney: (amount: number) => string
  onToggleFavorite: () => void
  onDetails: () => void
}

export default function HotelCard({
  hotel,
  favorite,
  formatMoney,
  onToggleFavorite,
  onDetails,
}: HotelCardProps) {
  const { t } = useTranslation('public')

  return (
    <article className="hotel-card">
      <div
        className="hotel-photo"
        role="img"
        aria-label={t('hotelDetail.photoOf', { hotel: hotel.name })}
        style={{ backgroundImage: hotel.image_url ? `url(${hotel.image_url})` : undefined }}
      >
        <span className="photo-tag">{t('listing.selected')}</span>
        <button
          className="heart"
          aria-label={favorite ? t('listing.removeFavorite') : t('listing.addFavorite')}
          aria-pressed={favorite}
          onClick={onToggleFavorite}
        >
          <Heart size={18} fill={favorite ? 'currentColor' : 'none'} />
        </button>
      </div>
      <div className="hotel-info">
        <div className="hotel-location"><MapPin size={14} />{hotel.city}</div>
        <h3>{hotel.name}</h3>
        <p>{hotel.description}</p>
        <div className="amenities">
          {hotel.amenities.slice(0, 3).map((amenity) => <span key={amenity}>{amenity}</span>)}
        </div>
        <div className="hotel-bottom">
          {hotel.price_from > 0 ? (
            <div>
              <small>{t('listing.startingAt')}</small>
              <strong>{formatMoney(hotel.price_from)} <small>{t('listing.perNight')}</small></strong>
            </div>
          ) : <span className="hotel-price-missing">{t('listing.priceUnavailable')}</span>}
          {Number(hotel.rating) > 0 && <span className="rating"><Star size={15} fill="currentColor" />{hotel.rating}</span>}
        </div>
        <button className="outline-btn" onClick={onDetails}>
          {t('listing.details')} <ArrowRight size={16} />
        </button>
      </div>
    </article>
  )
}
