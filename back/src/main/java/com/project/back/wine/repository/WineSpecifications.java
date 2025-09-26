package com.project.back.wine.repository;

import com.project.back.common.domain.Wine;
import com.project.back.wine.dto.request.WineListRequest;
import org.springframework.data.jpa.domain.Specification;

public class WineSpecifications {

    public static Specification<Wine> withFilters(WineListRequest filter) {
        Specification<Wine> spec = Specification.unrestricted();

        // 검색어: name, winery LIKE (대소문자 무시)
        if (filter.getQuery() != null && !filter.getQuery().isBlank()) {
            String keyword = "%" + filter.getQuery().toLowerCase() + "%";
            spec = spec.and((root, query, cb) -> {
                if (query != null) {
                    query.distinct(true); // 중복 제거
                }
                return cb.or(
                        cb.like(cb.lower(root.get("name")), keyword),
                        cb.like(cb.lower(root.get("winery")), keyword)
                );
            });
        }

        // 종류 (type IN)
        if (filter.getType() != null && !filter.getType().isEmpty()) {
            spec = spec.and((root, query, cb) -> root.get("type").in(filter.getType()));
        }

        // 가격 범위
        if (filter.getPrice() != null) {
            Integer min = filter.getPrice().getMin();
            Integer max = filter.getPrice().getMax();
            if (min != null && max != null) {
                spec = spec.and((root, query, cb) -> cb.between(root.get("price"), min, max));
            } else if (min != null) {
                spec = spec.and((root, query, cb) -> cb.greaterThanOrEqualTo(root.get("price"), min));
            } else if (max != null) {
                spec = spec.and((root, query, cb) -> cb.lessThanOrEqualTo(root.get("price"), max));
            }
        }

        // 평점 (expert_rating >=)
        if (filter.getExpertRating() != null) {
            spec = spec.and((root, query, cb) -> cb.greaterThanOrEqualTo(root.get("expertRating"), filter.getExpertRating()));
        }

        // 맛 (taste)
        if (filter.getTaste() != null) {
            if (filter.getTaste().getSweet() != null) {
                spec = spec.and((root, query, cb) -> cb.lessThanOrEqualTo(root.get("sweet"), filter.getTaste().getSweet()));
            }
            if (filter.getTaste().getAcidic() != null) {
                spec = spec.and((root, query, cb) -> cb.lessThanOrEqualTo(root.get("acidic"), filter.getTaste().getAcidic()));
            }
            if (filter.getTaste().getTannic() != null) {
                spec = spec.and((root, query, cb) -> cb.lessThanOrEqualTo(root.get("tannic"), filter.getTaste().getTannic()));
            }
            if (filter.getTaste().getBold() != null) {
                spec = spec.and((root, query, cb) -> cb.lessThanOrEqualTo(root.get("bold"), filter.getTaste().getBold()));
            }
        }

        // 국가 (country IN)
        if (filter.getCountries() != null && !filter.getCountries().isEmpty()) {
            spec = spec.and((root, query, cb) -> root.get("country").in(filter.getCountries()));
        }

        return spec;
    }
}
